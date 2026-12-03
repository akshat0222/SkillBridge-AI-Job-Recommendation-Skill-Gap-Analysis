from io import BytesIO

import docx
import pymupdf
import pytest

from jobmatch.gaps import analyze, split_job_gap
from jobmatch.matcher import Matcher
from jobmatch.parser import parse_resume, scrub
from jobmatch.skills import extract_skills


def test_parse_resume_sections_and_pii(sample_resume_bytes):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    assert {"skills", "experience", "projects", "education", "summary"} <= set(resume.sections)
    assert resume.has_email and resume.has_phone
    assert "example.com" not in resume.clean
    assert "Aarav" not in resume.clean
    assert "98765" not in scrub(resume.raw)


def _as_docx(text: str) -> bytes:
    document = docx.Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _as_pdf(text: str) -> bytes:
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_textbox(pymupdf.Rect(40, 40, 560, 800), text, fontsize=9)
    return pdf.tobytes()


@pytest.mark.parametrize("name,convert", [("resume.docx", _as_docx), ("resume.pdf", _as_pdf)])
def test_parse_docx_and_pdf(sample_resume_bytes, name, convert):
    resume = parse_resume(convert(sample_resume_bytes.decode()), name)
    assert "skills" in resume.sections and "experience" in resume.sections
    assert {"Python", "SQL", "Flask"} <= set(extract_skills(resume.clean))


def test_rejects_empty_or_unsupported():
    with pytest.raises(ValueError):
        parse_resume(b"too short", "resume.txt")
    with pytest.raises(ValueError):
        parse_resume(b"x" * 500, "resume.png")


def test_ranking_prefers_relevant_jobs(sample_resume_bytes, sample_jobs):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    skills = extract_skills(resume.clean)
    ranked = Matcher(sample_jobs).rank(resume.clean, skills)
    top_titles = [m.job.title for m in ranked[:3]]
    assert "Data Scientist" in top_titles
    assert ranked[-1].job.title in {"Sales Executive", "Java Developer", "DevOps Engineer", "Frontend Developer"}
    assert all(0 <= m.score <= 1 for m in ranked)


def test_gap_analysis(sample_resume_bytes, sample_jobs):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    skills = extract_skills(resume.clean)
    ranked = Matcher(sample_jobs).rank(resume.clean, skills)
    gaps = analyze(ranked, top_k=4)
    names = [g.skill for g in gaps]
    assert "Python" not in names
    assert "Statistics" in names
    must, nice = split_job_gap(next(m for m in ranked if m.job.title == "Data Scientist"))
    assert "Statistics" in must
    assert "TensorFlow" in nice
