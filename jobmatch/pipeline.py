from dataclasses import dataclass, field

from . import ats
from .embeddings import document_vector
from .fetcher import fetch_jobs, search_keywords
from .gaps import analyze, improvement_areas, strengths
from .matcher import Matcher
from .parser import parse_resume
from .skills import extract_skills
from .trends import cluster_jobs


@dataclass
class Analysis:
    resume: object
    skills: list
    keywords: list
    status: dict
    matcher: Matcher
    matches: list
    gaps: list
    strengths: list
    areas: list
    ats: object
    vector: object
    clusters: list = field(default_factory=list)

    @property
    def target_role(self) -> str:
        return self.matches[0].job.title if self.matches else "Software roles"


def run(data: bytes, filename: str, portals: list, extra_keywords: list = None, per_query: int = 20) -> Analysis:
    resume = parse_resume(data, filename)
    skills = extract_skills(resume.clean)
    keywords = list(dict.fromkeys([k for k in (extra_keywords or []) if k] + search_keywords(skills)))[:4]
    report = fetch_jobs(keywords, portals=portals, limit=per_query)
    if not report.jobs:
        raise RuntimeError("No jobs could be fetched right now. Check your internet connection or pick more portals.")
    vector = document_vector(resume.clean)
    matcher = Matcher(report.jobs)
    matches = matcher.rank(resume.clean, skills, resume_vector=vector)
    gaps = analyze(matches)
    top_core = list(dict.fromkeys(s for m in matches[:5] for s in m.job.core))[:15]
    ats_report = ats.evaluate(resume, top_core)
    return Analysis(
        resume=resume,
        skills=skills,
        keywords=keywords,
        status=report.status,
        matcher=matcher,
        matches=matches,
        gaps=gaps,
        strengths=strengths(matches),
        areas=improvement_areas(gaps, resume, ats_report),
        ats=ats_report,
        vector=vector,
        clusters=cluster_jobs(matcher.jobs, matcher.vectors),
    )
