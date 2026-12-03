import json
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

import spacy
from spacy.matcher import PhraseMatcher

from .config import DATA_DIR

CASE_SENSITIVE = {
    "c", "r", "go", "swift", "spring", "express", "node", "word", "rest", "unity", "dart", "solid",
    "lambda", "rails", "hive", "spark", "os", "cv", "ml", "rl", "dl", "ts", "tf", "py", "hr", "qa",
    "ann", "eda", "cad", "dns", "torch", "sre", "iac", "elk", "ror", "drf", "jpa", "gst", "brd",
    "security", "testing", "cloud", "operations", "monitoring", "reporting", "analytics", "accounts",
    "hiring", "onboarding", "collaboration", "routing", "switching", "containers", "sales", "rag",
    "frontend", "backend", "front end", "back end", "server side", "probability", "payroll", "logistics",
}
SOFT_CATEGORIES = {"Soft Skills"}


@dataclass(frozen=True)
class Skill:
    name: str
    category: str
    days: int
    docs: str
    aliases: tuple = ()

    @property
    def is_soft(self) -> bool:
        return self.category in SOFT_CATEGORIES


@lru_cache(maxsize=1)
def taxonomy() -> dict:
    entries = json.loads((DATA_DIR / "skills.json").read_text(encoding="utf-8"))
    return {
        e["name"]: Skill(e["name"], e["category"], e["days"], e["docs"], tuple(e["aliases"]))
        for e in entries
    }


@lru_cache(maxsize=1)
def _alias_index() -> dict:
    index = {}
    for skill in taxonomy().values():
        for term in (skill.name, *skill.aliases):
            index[_key(term)] = skill.name
    return index


def _key(term: str) -> str:
    return re.sub(r"[^a-z0-9+#.]+", " ", term.lower()).strip()


@lru_cache(maxsize=1)
def _pipeline():
    nlp = spacy.blank("en")
    lower = PhraseMatcher(nlp.vocab, attr="LOWER")
    exact = PhraseMatcher(nlp.vocab, attr="ORTH")
    for skill in taxonomy().values():
        loose, strict = [], []
        for term in {skill.name, *skill.aliases}:
            if term.lower() in CASE_SENSITIVE:
                variants = {term, term.upper(), term.title(), skill.name}
                strict.extend(nlp.make_doc(v) for v in variants)
            else:
                loose.append(nlp.make_doc(term))
        if loose:
            lower.add(skill.name, loose)
        if strict:
            exact.add(skill.name, strict)
    return nlp, lower, exact


def extract_skills(text: str) -> list:
    nlp, lower, exact = _pipeline()
    doc = nlp.make_doc(text)
    counts = Counter()
    for matcher in (lower, exact):
        for match_id, _, _ in matcher(doc):
            counts[nlp.vocab.strings[match_id]] += 1
    return [name for name, _ in counts.most_common()]


def normalize(raw: str) -> str | None:
    key = _key(raw)
    if not key:
        return None
    if key in _alias_index():
        return _alias_index()[key]
    stripped = re.sub(r"\(.*?\)", "", raw).strip()
    if stripped != raw:
        return normalize(stripped) or _from_parenthesis(raw)
    found = extract_skills(raw)
    return found[0] if len(found) == 1 and len(key.split()) <= 4 else None


def _from_parenthesis(raw: str) -> str | None:
    inner = re.findall(r"\((.*?)\)", raw)
    return normalize(inner[0]) if inner else None


def normalize_many(raw_tags) -> list:
    seen = []
    for tag in raw_tags:
        name = normalize(str(tag))
        if name and name not in seen:
            seen.append(name)
    return seen


def get(name: str) -> Skill | None:
    return taxonomy().get(name)


def category_of(name: str) -> str:
    skill = get(name)
    return skill.category if skill else "Other"
