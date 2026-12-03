from functools import lru_cache

import numpy as np

from .config import EMBED_MODEL


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBED_MODEL, device="cpu")


def encode(texts: list) -> np.ndarray:
    if not texts:
        return np.zeros((0, 384), dtype="float32")
    vectors = model().encode(texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors, dtype="float32")


def chunks(text: str, size: int = 180, overlap: int = 30) -> list:
    words = text.split()
    if len(words) <= size:
        return [" ".join(words)]
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, len(words) - overlap, step)]


def document_vector(text: str) -> np.ndarray:
    vectors = encode(chunks(text))
    mean = vectors.mean(axis=0)
    return mean / (np.linalg.norm(mean) or 1.0)
