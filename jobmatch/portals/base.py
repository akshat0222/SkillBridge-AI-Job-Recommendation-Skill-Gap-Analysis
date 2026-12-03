import re
from dataclasses import asdict, dataclass, field
from html import unescape

import requests

from ..config import HTTP_TIMEOUT, USER_AGENT


@dataclass
class Job:
    title: str
    company: str
    url: str
    source: str
    location: str = ""
    description: str = ""
    skills: list = field(default_factory=list)
    core: list = field(default_factory=list)
    salary: str = ""
    experience: str = ""
    posted: str = ""
    remote: bool = False

    @property
    def key(self) -> str:
        return f"{self.title.lower().strip()}|{self.company.lower().strip()}"

    @property
    def text(self) -> str:
        return f"{self.title}. Skills: {', '.join(self.skills)}. {self.description}"

    def to_dict(self) -> dict:
        return asdict(self)


class Portal:
    name = ""
    region = ""
    homepage = ""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})

    def get(self, url: str, **params):
        response = self.session.get(url, params=params or None, timeout=HTTP_TIMEOUT)
        response.raise_for_status()
        return response

    def search(self, keyword: str, limit: int = 25) -> list:
        raise NotImplementedError


def strip_html(html: str, limit: int = 1500) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html or "", flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", unescape(text)).strip()
    return text[:limit]


def slugify(keyword: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")


def matches(keyword: str, *fields) -> bool:
    haystack = " ".join(str(f) for f in fields).lower()
    return all(word in haystack for word in keyword.lower().split())
