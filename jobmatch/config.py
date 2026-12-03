from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CACHE_DIR = ROOT.parent / ".cache"
CACHE_DIR.mkdir(exist_ok=True)

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GEN_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"

WEIGHTS = {"embedding": 0.5, "tfidf": 0.2, "skills": 0.3}

HTTP_TIMEOUT = 20
CACHE_TTL_SECONDS = 6 * 60 * 60
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)
