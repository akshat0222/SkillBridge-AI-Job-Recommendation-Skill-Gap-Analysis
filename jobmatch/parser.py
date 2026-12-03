import re
from dataclasses import dataclass, field
from datetime import date
from io import BytesIO

import docx
import pymupdf

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{2,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4,6}")
URL = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github)\.com/\S+", re.I)
MONTHS = "jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec"
DATE_RANGE = re.compile(
    rf"(?:(?:{MONTHS})[a-z]*\.?\s*)?((?:19|20)\d{{2}})\s*(?:-|–|—|to)\s*"
    rf"(?:(?:{MONTHS})[a-z]*\.?\s*)?((?:19|20)\d{{2}}|present|current|now|till date|ongoing)",
    re.I,
)
EXPLICIT_YEARS = re.compile(r"(\d{1,2}(?:\.\d)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)", re.I)

SECTION_ALIASES = {
    "summary": ["summary", "profile", "objective", "about me", "career objective", "professional summary"],
    "experience": ["experience", "work experience", "professional experience", "employment history", "internships", "internship", "work history"],
    "education": ["education", "academic background", "academics", "qualifications", "educational qualifications"],
    "skills": ["skills", "technical skills", "key skills", "core competencies", "tech stack", "skills summary", "technologies"],
    "projects": ["projects", "academic projects", "personal projects", "key projects"],
    "certifications": ["certifications", "certificates", "courses", "licenses", "training"],
    "achievements": ["achievements", "awards", "honors", "accomplishments", "extracurricular", "activities"],
}
HEADER_LOOKUP = {alias: key for key, aliases in SECTION_ALIASES.items() for alias in aliases}


@dataclass
class Resume:
    raw: str
    clean: str
    sections: dict = field(default_factory=dict)
    has_email: bool = False
    has_phone: bool = False
    links: list = field(default_factory=list)
    years_experience: float = 0.0

    @property
    def word_count(self) -> int:
        return len(self.raw.split())


def extract_text(data: bytes, filename: str) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            return "\n".join(page.get_text() for page in pdf)
    if name.endswith(".docx"):
        document = docx.Document(BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file type. Upload a PDF, DOCX or TXT resume.")


def scrub(text: str) -> str:
    text = EMAIL.sub(" ", text)
    text = URL.sub(" ", text)
    text = PHONE.sub(" ", text)
    lines = [line for line in text.splitlines() if line.strip()]
    if lines and len(lines[0].split()) <= 4 and not _header_key(lines[0]):
        lines = lines[1:]
    return re.sub(r"[ \t]+", " ", "\n".join(lines)).strip()


def _header_key(line: str) -> str | None:
    cleaned = re.sub(r"[^a-z ]", "", line.lower()).strip()
    if not cleaned or len(cleaned.split()) > 4:
        return None
    return HEADER_LOOKUP.get(cleaned)


def split_sections(text: str) -> dict:
    sections = {"header": []}
    current = "header"
    for line in text.splitlines():
        key = _header_key(line)
        if key:
            current = key
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}


def estimate_experience(text: str) -> float:
    explicit = [float(m) for m in EXPLICIT_YEARS.findall(text)]
    if explicit:
        return max(explicit)
    this_year = date.today().year
    months = 0
    for start, end in DATE_RANGE.findall(text):
        end_year = this_year if not end.isdigit() else int(end)
        start_year = int(start)
        if start_year <= end_year <= this_year:
            months += max(end_year - start_year, 0) * 12 or 6
    return round(min(months / 12, 40), 1)


def parse_resume(data: bytes, filename: str) -> Resume:
    raw = extract_text(data, filename)
    if len(raw.split()) < 30:
        raise ValueError("Could not read enough text from this file. Scanned or image-only resumes are not supported.")
    sections = split_sections(raw)
    experience_text = sections.get("experience", raw)
    return Resume(
        raw=raw,
        clean=scrub(raw),
        sections=sections,
        has_email=bool(EMAIL.search(raw)),
        has_phone=bool(PHONE.search(raw)),
        links=URL.findall(raw),
        years_experience=estimate_experience(experience_text),
    )
