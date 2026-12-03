import re
from dataclasses import dataclass, field

from .skills import extract_skills

STRONG_VERBS = {
    "achieved", "analyzed", "architected", "automated", "built", "created", "delivered", "deployed", "designed",
    "developed", "drove", "engineered", "established", "implemented", "improved", "increased", "launched", "led",
    "managed", "mentored", "optimized", "orchestrated", "owned", "reduced", "refactored", "resolved", "scaled",
    "shipped", "spearheaded", "streamlined", "trained", "migrated", "integrated", "researched", "modeled",
    "visualized", "coordinated", "negotiated", "organized", "generated", "accelerated", "boosted", "cut", "won",
}
WEAK_STARTS = ("responsible for", "worked on", "helped", "assisted", "involved in", "participated in", "tasked with", "duties included", "handled")
CLICHES = ("hard working", "hardworking", "team player", "go-getter", "self-motivated", "detail-oriented", "think outside the box", "synergy", "results-driven", "dynamic")
PRONOUNS = re.compile(r"\b(I|me|my|myself)\b")
NUMBER = re.compile(r"\d+\s*%|\$\s?\d|₹\s?\d|\b\d+[kKmM]?\+?\b")
BULLET = re.compile(r"^\s*(?:[-•*▪●◦‣·]|\d+\.)\s*")
REQUIRED_SECTIONS = {"experience": 6, "education": 4, "skills": 6, "projects": 4}


@dataclass
class Check:
    name: str
    score: float
    max_score: float
    notes: list = field(default_factory=list)


@dataclass
class ATSReport:
    score: int
    checks: list
    suggestions: list
    keywords_found: list
    keywords_missing: list
    weak_bullets: list


def bullets(text: str) -> list:
    lines = [line.strip() for line in text.splitlines()]
    marked = [BULLET.sub("", l) for l in lines if BULLET.match(l) and len(l.split()) > 3]
    if marked:
        return marked
    return [l for l in lines if 6 <= len(l.split()) <= 40 and l[0].isalpha()]


def _contact(resume) -> Check:
    notes, score = [], 0
    score += 4 if resume.has_email else 0
    score += 3 if resume.has_phone else 0
    has_profile = any(re.search(r"linkedin|github", link, re.I) for link in resume.links)
    score += 3 if has_profile else 0
    if not resume.has_email:
        notes.append("Add a professional email address at the top.")
    if not resume.has_phone:
        notes.append("Add a phone number so recruiters can reach you.")
    if not has_profile:
        notes.append("Add your LinkedIn and GitHub/portfolio links.")
    return Check("Contact details", score, 10, notes)


def _sections(resume) -> Check:
    score, notes = 0, []
    for name, points in REQUIRED_SECTIONS.items():
        if name in resume.sections:
            score += points
        else:
            notes.append(f"Add a clearly titled '{name.title()}' section.")
    return Check("Standard sections", score, 20, notes)


def _keywords(resume_skills: list, target_skills: list) -> tuple:
    if not target_skills:
        return Check("Keyword match", 15, 25, ["Select a target job to measure keyword match precisely."]), [], []
    owned = set(resume_skills)
    found = [s for s in target_skills if s in owned]
    missing = [s for s in target_skills if s not in owned]
    ratio = len(found) / len(target_skills)
    notes = [f"Work these keywords in where truthful: {', '.join(missing[:8])}."] if missing else []
    return Check("Keyword match", round(25 * ratio, 1), 25, notes), found, missing


def _impact(items: list) -> tuple:
    if not items:
        return Check("Action verbs", 0, 10, ["Describe your work as bullet points that start with action verbs."]), Check("Quantified impact", 0, 10, ["Add numbers to show impact."]), []
    strong = sum(1 for b in items if b.split()[0].lower().strip(",.") in STRONG_VERBS)
    weak = [b for b in items if b.lower().startswith(WEAK_STARTS)]
    numbered = sum(1 for b in items if NUMBER.search(b))
    verb_ratio = strong / len(items)
    number_ratio = numbered / len(items)
    verb_notes = [f"{len(weak)} bullet(s) start with weak phrases like 'Responsible for'. Lead with what you did."] if weak else []
    if verb_ratio < 0.5:
        verb_notes.append("Start more bullets with strong verbs such as Built, Led, Optimized, Automated.")
    number_notes = [] if number_ratio >= 0.4 else ["Quantify results: %, time saved, users, revenue, accuracy, team size."]
    return (
        Check("Action verbs", round(10 * min(verb_ratio / 0.6, 1), 1), 10, verb_notes),
        Check("Quantified impact", round(10 * min(number_ratio / 0.4, 1), 1), 10, number_notes),
        weak,
    )


def _length(resume) -> Check:
    words = resume.word_count
    target_high = 900 if resume.years_experience >= 5 else 700
    if 300 <= words <= target_high:
        return Check("Length", 10, 10, [])
    if words < 300:
        return Check("Length", 5, 10, [f"Your resume has {words} words; expand projects and experience to 400-700 words."])
    return Check("Length", 6, 10, [f"Your resume has {words} words; trim it to around {target_high} so it fits one or two pages."])


def _readability(resume) -> Check:
    text, score, notes = resume.raw, 15, []
    pronouns = len(PRONOUNS.findall(text))
    if pronouns > 3:
        score -= 3
        notes.append("Avoid first-person pronouns (I, my); write bullets in implied first person.")
    cliches = [c for c in CLICHES if c in text.lower()]
    if cliches:
        score -= 3
        notes.append(f"Replace clichés with evidence: {', '.join(cliches[:4])}.")
    odd = len(re.findall(r"[^\x00-\x7F₹•–—’“”‘é]", text))
    if odd > 20:
        score -= 4
        notes.append("Remove icons, emojis or special symbols; ATS parsers often turn them into garbage.")
    long_lines = sum(1 for line in text.splitlines() if len(line) > 220)
    if long_lines > 2:
        score -= 3
        notes.append("Break long paragraphs into short bullet points.")
    if text.count("|") > 25:
        score -= 2
        notes.append("Heavy table or column layouts confuse ATS parsers; prefer a single-column layout.")
    return Check("Readability & format", max(score, 0), 15, notes)


def evaluate(resume, target_skills: list = None) -> ATSReport:
    resume_skills = extract_skills(resume.raw)
    experience_text = "\n".join(resume.sections.get(k, "") for k in ("experience", "projects")) or resume.raw
    items = bullets(experience_text)
    keyword_check, found, missing = _keywords(resume_skills, target_skills or [])
    verbs, impact, weak = _impact(items)
    checks = [_contact(resume), _sections(resume), keyword_check, verbs, impact, _length(resume), _readability(resume)]
    score = round(sum(c.score for c in checks) / sum(c.max_score for c in checks) * 100)
    suggestions = [note for c in sorted(checks, key=lambda c: c.score / c.max_score) for note in c.notes]
    return ATSReport(score, checks, suggestions, found, missing, weak)
