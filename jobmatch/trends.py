import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from .skills import category_of, get

TITLE_NOISE = re.compile(
    r"\b(senior|sr|junior|jr|lead|principal|staff|intern|internship|trainee|fresher|associate|remote|hybrid|"
    r"i{1,3}|iv|\d+|urgent|hiring|immediate|joiner|wfh|work from home|f/m/d|m/w/d|m/f/d)\b|[\(\)\[\]\-–|/,:]+",
    re.I,
)


@dataclass
class Cluster:
    label: str
    size: int
    centroid: np.ndarray
    members: list
    top_skills: list = field(default_factory=list)


def age_days(posted: str) -> int | None:
    text = (posted or "").lower().strip()
    if not text:
        return None
    try:
        return (date.today() - datetime.strptime(text[:10], "%Y-%m-%d").date()).days
    except ValueError:
        pass
    if any(w in text for w in ("today", "just now", "hour", "minute", "few")):
        return 0
    number = re.search(r"(\d+)", text)
    n = int(number.group(1)) if number else 1
    for unit, days in (("day", 1), ("week", 7), ("month", 30), ("year", 365)):
        if unit in text:
            return n * days
    return None


def role_label(titles: list, skills: Counter) -> str:
    cleaned = [re.sub(r"\s+", " ", TITLE_NOISE.sub(" ", t)).strip().title() for t in titles]
    cleaned = [c for c in cleaned if 1 <= len(c.split()) <= 4]
    if cleaned:
        common, freq = Counter(cleaned).most_common(1)[0]
        if freq >= 2:
            return common
    words = Counter(w for c in cleaned for w in c.split() if len(w) > 2)
    top = [w for w, _ in words.most_common(2)]
    if top:
        return " ".join(top) + " Roles"
    return f"{skills.most_common(1)[0][0]} Roles" if skills else "General Roles"


def cluster_jobs(jobs: list, vectors: np.ndarray, max_k: int = 8) -> list:
    n = len(jobs)
    if n < 8:
        labels = np.zeros(n, dtype=int)
    else:
        best_score, labels = -1, None
        for k in range(2, min(max_k, n // 4) + 1):
            model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(vectors)
            score = silhouette_score(vectors, model.labels_)
            if score > best_score:
                best_score, labels = score, model.labels_
    clusters = []
    for cid in sorted(set(labels)):
        idx = [i for i, l in enumerate(labels) if l == cid]
        members = [jobs[i] for i in idx]
        tally = Counter(s for j in members for s in j.skills)
        centroid = vectors[idx].mean(axis=0)
        clusters.append(Cluster(
            label=role_label([j.title for j in members], tally),
            size=len(members),
            centroid=centroid / (np.linalg.norm(centroid) or 1),
            members=members,
            top_skills=[(s, round(c / len(members), 2)) for s, c in tally.most_common(12)],
        ))
    seen = Counter()
    for c in clusters:
        seen[c.label] += 1
        if seen[c.label] > 1:
            c.label = f"{c.label} ({seen[c.label]})"
    clusters.sort(key=lambda c: c.size, reverse=True)
    return clusters


def skill_demand(jobs: list, top: int = 20) -> list:
    tally = Counter(s for j in jobs for s in j.skills)
    return [(s, round(c / max(len(jobs), 1), 3)) for s, c in tally.most_common(top)]


def rising_skills(jobs: list, recent_days: int = 14, top: int = 10) -> list:
    recent = [j for j in jobs if (a := age_days(j.posted)) is not None and a <= recent_days]
    older = [j for j in jobs if (a := age_days(j.posted)) is not None and a > recent_days]
    if len(recent) < 5 or len(older) < 5:
        return []
    r = Counter(s for j in recent for s in j.skills)
    o = Counter(s for j in older for s in j.skills)
    growth = []
    for skill in set(r) | set(o):
        share_r, share_o = r[skill] / len(recent), o[skill] / len(older)
        if r[skill] >= 2:
            growth.append((skill, round(share_r - share_o, 3), round(share_r, 3), round(share_o, 3)))
    growth.sort(key=lambda g: g[1], reverse=True)
    return growth[:top]


def radar(resume_skills: list, cluster: Cluster) -> tuple:
    owned = set(resume_skills)
    demand, covered = Counter(), Counter()
    for skill, share in cluster.top_skills:
        if (s := get(skill)) and s.is_soft:
            continue
        category = category_of(skill)
        demand[category] += share
        if skill in owned:
            covered[category] += share
    categories = [c for c, _ in demand.most_common(7)]
    yours = [round(100 * covered[c] / demand[c]) for c in categories]
    return categories, yours


def fit(resume_vector: np.ndarray, resume_skills: list, cluster: Cluster) -> float:
    owned = set(resume_skills)
    hard = [(s, share) for s, share in cluster.top_skills if not ((k := get(s)) and k.is_soft)]
    total = sum(share for _, share in hard)
    coverage = sum(share for s, share in hard if s in owned) / total if total else 0.0
    similarity = float(np.clip((resume_vector @ cluster.centroid - 0.2) / 0.6, 0, 1))
    return round(0.5 * similarity + 0.5 * coverage, 3)


def career_paths(resume_vector: np.ndarray, resume_skills: list, clusters: list, n: int = 3) -> list:
    owned = set(resume_skills)
    paths = []
    for c in clusters:
        needed = [s for s, share in c.top_skills if s not in owned and share >= 0.15][:5]
        have = [s for s, _ in c.top_skills if s in owned][:5]
        paths.append({"role": c.label, "similarity": fit(resume_vector, resume_skills, c), "jobs": c.size, "learn": needed, "have": have})
    paths.sort(key=lambda p: p["similarity"], reverse=True)
    return paths[:n]
