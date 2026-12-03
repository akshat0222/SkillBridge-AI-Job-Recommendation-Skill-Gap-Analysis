from dataclasses import dataclass, field

import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import WEIGHTS
from .embeddings import document_vector, encode
from .skills import get


@dataclass
class Match:
    job: object
    score: float
    embedding: float
    tfidf: float
    overlap: float | None
    matched: list = field(default_factory=list)
    missing: list = field(default_factory=list)

    @property
    def percent(self) -> int:
        return round(self.score * 100)


def hard_skills(skills) -> list:
    return [s for s in skills if not ((skill := get(s)) and skill.is_soft)]


def skill_overlap(resume_skills, job_skills) -> tuple:
    required = hard_skills(job_skills)
    owned = set(resume_skills)
    matched = [s for s in required if s in owned]
    missing = [s for s in required if s not in owned]
    ratio = len(matched) / len(required) if required else None
    return ratio, matched, missing


def calibrate(similarity: float, low: float = 0.15, high: float = 0.65) -> float:
    return float(np.clip((similarity - low) / (high - low), 0, 1))


class Matcher:
    def __init__(self, jobs: list, weights: dict = None):
        self.jobs = jobs
        self.weights = weights or WEIGHTS
        texts = [job.text for job in jobs]
        self.vectors = encode(texts)
        self.index = faiss.IndexFlatIP(self.vectors.shape[1])
        self.index.add(self.vectors)
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        self.job_tfidf = self.vectorizer.fit_transform(texts)

    def similarities(self, resume_text: str, resume_vector=None) -> tuple:
        vector = resume_vector if resume_vector is not None else document_vector(resume_text)
        scores, ids = self.index.search(vector.reshape(1, -1).astype("float32"), len(self.jobs))
        dense = np.zeros(len(self.jobs))
        dense[ids[0]] = scores[0]
        sparse = (self.job_tfidf @ self.vectorizer.transform([resume_text]).T).toarray().ravel()
        return dense, sparse

    def rank(self, resume_text: str, resume_skills: list, top_n: int = None, resume_vector=None) -> list:
        dense, sparse = self.similarities(resume_text, resume_vector)
        sparse_scaled = sparse / sparse.max() if sparse.max() > 0 else sparse
        w = self.weights
        results = []
        for i, job in enumerate(self.jobs):
            emb = calibrate(dense[i])
            ratio, matched, missing = skill_overlap(resume_skills, job.skills)
            if ratio is None:
                text_weight = w["embedding"] + w["tfidf"]
                score = (w["embedding"] * emb + w["tfidf"] * sparse_scaled[i]) / text_weight if text_weight else 0.0
            else:
                score = w["embedding"] * emb + w["tfidf"] * sparse_scaled[i] + w["skills"] * ratio
            results.append(Match(job, float(score), emb, float(sparse_scaled[i]), ratio, matched, missing))
        results.sort(key=lambda m: m.score, reverse=True)
        return results[:top_n] if top_n else results
