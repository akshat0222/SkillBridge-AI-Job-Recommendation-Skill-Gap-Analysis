from jobmatch.embeddings import document_vector
from jobmatch.gaps import analyze
from jobmatch.generator import QUESTION, interview_questions, keeps_facts, rule_rewrite
from jobmatch.matcher import Matcher
from jobmatch.parser import parse_resume
from jobmatch.simulator import best_next_skills, simulate
from jobmatch.skills import extract_skills
from jobmatch.trends import age_days, career_paths, cluster_jobs, radar, role_label


def test_age_parsing():
    assert age_days("1 week ago") == 7
    assert age_days("3 days ago") == 3
    assert age_days("Today") == 0
    assert age_days("") is None


def test_role_label_strips_noise():
    from collections import Counter
    assert role_label(["Senior Data Analyst", "Data Analyst - Remote", "Jr. Data Analyst"], Counter()) == "Data Analyst"


def test_simulation_adding_missing_skill_helps(sample_resume_bytes, sample_jobs):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    skills = extract_skills(resume.clean)
    matcher = Matcher(sample_jobs)
    base = matcher.rank(resume.clean, skills)
    sim = simulate(matcher, resume.clean, skills, ["Statistics", "TensorFlow"], base)
    assert sim.avg_after > sim.avg_before
    ranked = best_next_skills(matcher, resume.clean, skills, analyze(base, top_k=5), base, candidates=4)
    assert len(ranked) == 4 and ranked[0][1] >= ranked[-1][1]


def test_clusters_radar_and_paths(sample_resume_bytes, sample_jobs):
    resume = parse_resume(sample_resume_bytes, "resume.txt")
    skills = extract_skills(resume.clean)
    matcher = Matcher(sample_jobs * 2)
    clusters = cluster_jobs(matcher.jobs, matcher.vectors)
    assert sum(c.size for c in clusters) == len(matcher.jobs)
    categories, yours = radar(skills, clusters[0])
    assert len(categories) == len(yours) and all(0 <= y <= 100 for y in yours)
    paths = career_paths(document_vector(resume.clean), skills, clusters)
    assert paths and paths[0]["similarity"] >= paths[-1]["similarity"]


def test_question_extraction_from_messy_model_output():
    reply = (
        '1. **Scenario:** You are working on churn.\n   - **Conceptual Question:**\n'
        '     "How would you approach building an ensemble model to forecast churn?"\n'
        "2. What is the difference between WHERE and HAVING in SQL?\n- Explain overfitting."
    )
    found = QUESTION.findall(reply.replace("**", ""))
    assert found == [
        "How would you approach building an ensemble model to forecast churn?",
        "What is the difference between WHERE and HAVING in SQL?",
    ]


def test_rewrites_that_invent_facts_are_rejected():
    original = "Responsible for preparing weekly sales reports in Excel"
    assert keeps_facts(original, "Prepared weekly sales reports in Excel for regional managers.")
    assert not keeps_facts(original, "Conducted monthly inventory audits, optimizing supply chain efficiency.")


def test_rule_rewrite_and_templates(sample_jobs):
    rewritten = rule_rewrite("Responsible for cleaning sales data using Pandas")
    assert rewritten.startswith("Cleaned sales data") and "[X%]" in rewritten
    assert rule_rewrite("Worked on a Flask dashboard for weekly reports").startswith("Built a Flask dashboard")
    assert rule_rewrite("Responsible for building 3 APIs").startswith("Built 3 APIs")
    questions = interview_questions(sample_jobs[0], use_model=False)
    assert any(q[0] == "Technical" for q in questions) and any(q[0] == "Behavioral" for q in questions)
