import json
import re
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.metrics import silhouette_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jobmatch import pipeline
from jobmatch.matcher import Matcher
from jobmatch.portals import PORTALS

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "Data analyst / ML": ("sample_resume.txt", r"data|analyst|analytics|machine learning|\bml\b|scientist|\bai\b|business intelligence|\bbi\b"),
    "Web developer": ("web_resume.txt", r"front ?-?end|react|web|javascript|full ?-?stack|node|mern|\bui\b|next\.?js"),
    "Java backend": ("java_resume.txt", r"java\b|spring|back ?-?end|microservice|software engineer|software developer"),
}
VARIANTS = {
    "TF-IDF only": {"embedding": 0.0, "tfidf": 1.0, "skills": 0.0},
    "Embedding only": {"embedding": 1.0, "tfidf": 0.0, "skills": 0.0},
    "Skill overlap only": {"embedding": 0.0, "tfidf": 0.0, "skills": 1.0},
    "Hybrid (0.5/0.2/0.3)": {"embedding": 0.5, "tfidf": 0.2, "skills": 0.3},
}


def precision(rel, k):
    return sum(rel[:k]) / k


def ndcg(rel, k):
    dcg = sum(r / np.log2(i + 2) for i, r in enumerate(rel[:k]))
    ideal = sorted(rel, reverse=True)
    idcg = sum(r / np.log2(i + 2) for i, r in enumerate(ideal[:k]))
    return dcg / idcg if idcg else 0.0


def main():
    out = {"cases": {}, "variants": {v: {"p5": [], "p10": [], "ndcg10": []} for v in VARIANTS}}
    for name, (file, pattern) in CASES.items():
        data = (ROOT / "samples" / file).read_bytes()
        start = time.perf_counter()
        analysis = pipeline.run(data, file, PORTALS)
        total = time.perf_counter() - start
        jobs = analysis.matcher.jobs
        start = time.perf_counter()
        Matcher(jobs)
        build = time.perf_counter() - start
        start = time.perf_counter()
        analysis.matcher.rank(analysis.resume.clean, analysis.skills, resume_vector=analysis.vector)
        rank = time.perf_counter() - start
        cluster_of = {}
        for ci, c in enumerate(analysis.clusters):
            for j in c.members:
                cluster_of[id(j)] = ci
        sil = silhouette_score(analysis.matcher.vectors, [cluster_of[id(j)] for j in jobs]) if len(analysis.clusters) > 1 else 0.0
        relevant = sum(bool(re.search(pattern, j.title, re.I)) for j in jobs)
        case = {
            "jobs": len(jobs), "relevant": relevant, "skills": analysis.skills, "keywords": analysis.keywords,
            "status": analysis.status, "pipeline_s": round(total, 2), "index_build_s": round(build, 2), "rank_s": round(rank, 3),
            "clusters": len(analysis.clusters), "silhouette": round(float(sil), 3), "ats": analysis.ats.score,
            "top": [(m.job.title, m.job.source, m.percent) for m in analysis.matches[:5]],
            "gaps": [(g.skill, g.priority, round(g.demand, 3)) for g in analysis.gaps[:6]],
        }
        for variant, weights in VARIANTS.items():
            analysis.matcher.weights = weights
            ranked = analysis.matcher.rank(analysis.resume.clean, analysis.skills, resume_vector=analysis.vector)
            rel = [int(bool(re.search(pattern, m.job.title, re.I))) for m in ranked]
            scores = {"p5": precision(rel, 5), "p10": precision(rel, 10), "ndcg10": ndcg(rel, 10)}
            case[variant] = {k: round(v, 3) for k, v in scores.items()}
            for k, v in scores.items():
                out["variants"][variant][k].append(v)
        out["cases"][name] = case
        print(name, json.dumps(case, default=str)[:600])
    out["mean"] = {v: {k: round(float(np.mean(x)), 3) for k, x in m.items()} for v, m in out["variants"].items()}
    print(json.dumps(out["mean"], indent=1))
    (ROOT / "samples" / "evaluation.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
