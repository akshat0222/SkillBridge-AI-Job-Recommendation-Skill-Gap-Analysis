import pytest

from jobmatch.fetcher import enrich
from jobmatch.portals import Job

SAMPLE_RESUME = """Aarav Sharma
aarav.sharma@example.com | +91 98765 43210 | linkedin.com/in/aarav
Summary
Final year computer science student who enjoys building data-driven web apps.
Skills
Python, SQL, Pandas, NumPy, Flask, HTML, CSS, Git, Machine Learning, scikit-learn, Communication
Experience
Data Science Intern, Acme Analytics (Jan 2025 - Jun 2025)
- Built a customer churn model with scikit-learn that improved recall by 18%
- Responsible for cleaning sales data using Pandas
- Worked on a Flask dashboard for weekly reports
Projects
Movie Recommender - built a content-based recommender using TF-IDF and cosine similarity in Python
Education
B.Tech Computer Science, 2022 - 2026, CGPA 8.4
"""

JOB_DATA = [
    ("Data Scientist", "Python, machine learning, SQL, statistics, TensorFlow. Build predictive models.", ["Python", "Machine Learning", "SQL", "Statistics"]),
    ("Machine Learning Engineer", "Deploy deep learning models with PyTorch, Docker and AWS. MLOps experience.", ["PyTorch", "Docker", "AWS"]),
    ("Data Analyst", "Excel, SQL, Power BI dashboards, pandas for analysis and reporting.", ["SQL", "Excel", "Power BI"]),
    ("Backend Python Developer", "Flask or Django REST APIs, PostgreSQL, Docker, Git.", ["Python", "Django", "REST API"]),
    ("Frontend Developer", "React, TypeScript, CSS, HTML, Redux, responsive design.", ["React", "TypeScript", "CSS"]),
    ("Sales Executive", "B2B sales, lead generation, CRM, negotiation and communication.", ["Sales", "CRM"]),
    ("Java Developer", "Java, Spring Boot, microservices, Hibernate, Kafka.", ["Java", "Spring Boot", "Microservices"]),
    ("DevOps Engineer", "Kubernetes, Terraform, CI/CD, Linux, AWS, monitoring with Prometheus.", ["Kubernetes", "Terraform", "Linux"]),
]


@pytest.fixture
def sample_resume_bytes():
    return SAMPLE_RESUME.encode()


@pytest.fixture
def sample_jobs():
    return [
        enrich(Job(title=t, company=f"Company {i}", url=f"https://example.com/{i}", source="Test", description=d, skills=s))
        for i, (t, d, s) in enumerate(JOB_DATA)
    ]
