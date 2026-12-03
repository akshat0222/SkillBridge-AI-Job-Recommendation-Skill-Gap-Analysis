from jobmatch import ats, roadmap
from jobmatch.gaps import analyze, improvement_areas
from jobmatch.matcher import Matcher
from jobmatch.parser import parse_resume
from jobmatch.report import build_pdf
from jobmatch.skills import extract_skills


def _pipeline(sample_resume_bytes, sample_jobs):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    skills = extract_skills(resume.clean)
    matches = Matcher(sample_jobs).rank(resume.clean, skills)
    return resume, skills, matches, analyze(matches, top_k=5)


def test_ats_flags_weak_bullets(sample_resume_bytes):
    report = ats.evaluate(parse_resume(sample_resume_bytes, "resume.txt"), ["Python", "Docker", "SQL"])
    assert 0 < report.score <= 100
    assert "Docker" in report.keywords_missing and "Python" in report.keywords_found
    assert any("Responsible for" in b for b in report.weak_bullets)


def test_roadmap_orders_prerequisites_and_is_contiguous(sample_resume_bytes, sample_jobs):
    _, skills, _, gaps = _pipeline(sample_resume_bytes, sample_jobs)
    plan = roadmap.build(gaps, skills, hours_per_day=2)
    names = [s.skill for s in plan.skills]
    if "Deep Learning" in names and "PyTorch" in names:
        assert names.index("Deep Learning") < names.index("PyTorch")
    day = 1
    for task in plan.tasks:
        assert task.day_start == day and task.day_end >= task.day_start
        day = task.day_end + 1
    assert plan.total_days == day - 1


def test_deadline_compresses_plan(sample_resume_bytes, sample_jobs):
    _, skills, _, gaps = _pipeline(sample_resume_bytes, sample_jobs)
    relaxed = roadmap.build(gaps, skills, hours_per_day=1)
    tight = roadmap.build(gaps, skills, hours_per_day=1, deadline_days=30)
    assert tight.total_days < relaxed.total_days


def test_pdf_builds(sample_resume_bytes, sample_jobs):
    resume, skills, matches, gaps = _pipeline(sample_resume_bytes, sample_jobs)
    report = ats.evaluate(resume)
    pdf = build_pdf(
        target_role="Data Scientist", resume_skills=skills, matches=matches, gaps=gaps,
        areas=improvement_areas(gaps, resume, report), roadmap=roadmap.build(gaps, skills), ats_report=report,
    )
    assert pdf.startswith(b"%PDF") and len(pdf) > 5000
