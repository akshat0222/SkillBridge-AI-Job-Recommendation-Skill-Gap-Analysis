import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from .config import CACHE_DIR, CACHE_TTL_SECONDS
from .portals import PORTALS, Job
from .skills import extract_skills, get, normalize_many

JOB_CACHE = CACHE_DIR / "jobs"
JOB_CACHE.mkdir(exist_ok=True)


@dataclass
class FetchReport:
    jobs: list = field(default_factory=list)
    keywords: list = field(default_factory=list)
    status: dict = field(default_factory=dict)


def search_keywords(resume_skills: list, count: int = 3) -> list:
    hard = [s for s in resume_skills if (skill := get(s)) and not skill.is_soft]
    preferred = [s for s in hard if get(s).category not in {"Tools", "Process"}]
    return (preferred or hard or ["software developer"])[:count]


def _cache_path(portal: str, keyword: str):
    digest = hashlib.md5(f"{portal}|{keyword.lower()}".encode()).hexdigest()
    return JOB_CACHE / f"{digest}.json"


def _cached(portal_cls, keyword: str, limit: int) -> list:
    path = _cache_path(portal_cls.name, keyword)
    if path.exists() and time.time() - path.stat().st_mtime < CACHE_TTL_SECONDS:
        return [Job(**j) for j in json.loads(path.read_text(encoding="utf-8"))]
    jobs = portal_cls().search(keyword, limit)
    path.write_text(json.dumps([j.to_dict() for j in jobs]), encoding="utf-8")
    return jobs


def enrich(job: Job) -> Job:
    tagged = normalize_many(job.skills)
    in_title = extract_skills(job.title)
    found = extract_skills(f"{job.title}. {job.description}")
    job.core = list(dict.fromkeys(in_title + tagged))
    job.skills = list(dict.fromkeys(job.core + found))
    return job


def fetch_jobs(keywords: list, portals=None, limit: int = 20) -> FetchReport:
    portals = portals or PORTALS
    report = FetchReport(keywords=keywords, status={p.name: 0 for p in portals})
    seen = {}
    tasks = [(p, k) for p in portals for k in keywords]
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(_cached, p, k, limit): (p, k) for p, k in tasks}
        for future in as_completed(futures):
            portal, _ = futures[future]
            try:
                results = future.result()
            except Exception as error:
                if not report.status[portal.name]:
                    report.status[portal.name] = f"unavailable ({type(error).__name__})"
                continue
            if isinstance(report.status[portal.name], int):
                report.status[portal.name] += len(results)
            else:
                report.status[portal.name] = len(results)
            for job in results:
                if job.title and job.url and job.key not in seen:
                    seen[job.key] = enrich(job)
    report.jobs = list(seen.values())
    return report
