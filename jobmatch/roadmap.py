import json
import math
from dataclasses import dataclass, field
from functools import lru_cache
from urllib.parse import quote_plus

from .config import DATA_DIR
from .skills import get

PREREQUISITES = {
    "Django": ["Python"], "Flask": ["Python"], "FastAPI": ["Python"], "Pandas": ["Python"], "NumPy": ["Python"],
    "scikit-learn": ["Python", "NumPy"], "Machine Learning": ["Python", "Statistics"], "Deep Learning": ["Machine Learning"],
    "TensorFlow": ["Deep Learning"], "PyTorch": ["Deep Learning"], "Natural Language Processing": ["Machine Learning"],
    "Computer Vision": ["Deep Learning"], "Generative AI": ["Deep Learning"], "LangChain": ["Generative AI"],
    "React": ["JavaScript", "HTML", "CSS"], "Angular": ["TypeScript"], "Vue.js": ["JavaScript"], "Next.js": ["React"],
    "Redux": ["React"], "TypeScript": ["JavaScript"], "Node.js": ["JavaScript"], "Express.js": ["Node.js"],
    "Spring Boot": ["Java"], "Hibernate": ["Java", "SQL"], "Kubernetes": ["Docker"], "Terraform": ["Cloud Computing"],
    "Apache Spark": ["Python", "SQL"], "Apache Airflow": ["Python"], "Power BI": ["Excel"], "MLOps": ["Machine Learning", "Docker"],
    "Microservices": ["REST API"], "Data Science": ["Python", "Statistics"], "Tableau": ["Data Visualization"], "React Native": ["React"], "Flutter": ["Dart"], "Data Engineering": ["SQL", "Python"],
}
PROJECTS = {
    "Programming": "Build a command-line tool that solves a daily problem (expense tracker, file organizer) and publish it on GitHub.",
    "Databases": "Design a normalized schema for a library or e-commerce store and write 20 real-world queries against it.",
    "Web Development": "Ship a full CRUD web app with authentication and deploy it on a free hosting tier.",
    "Mobile": "Publish a small mobile app (habit tracker or notes) with local storage and a clean UI.",
    "AI / ML": "Train, evaluate and deploy a model on a public Kaggle dataset behind a small web demo.",
    "Data": "Analyze a public dataset end to end and publish a dashboard with 5 business insights.",
    "Cloud & DevOps": "Containerize an app, add a CI pipeline and deploy it to a free cloud tier with monitoring.",
    "Testing": "Write an automated test suite for an open-source web app and report coverage.",
    "Security": "Complete beginner rooms on TryHackMe and write up a vulnerability assessment of a demo app.",
    "Design": "Redesign the onboarding flow of a popular app and present it as a Figma case study.",
    "Marketing": "Plan and run a mini campaign for a local business or college club and report the metrics.",
    "Business": "Write a case study analyzing a real company problem with data and recommendations.",
    "Finance": "Build a financial model of a listed company in a spreadsheet with three scenarios.",
    "CS Fundamentals": "Solve 40 curated problems on LeetCode/GFG and write explanations for 10 of them.",
}
STAGES = [
    (0.3, "Fundamentals", "Learn the core concepts and syntax from the official docs; make concise notes."),
    (0.4, "Hands-on practice", "Work through exercises and rebuild 2-3 tutorial examples without looking."),
    (0.3, "Mini project", "Apply it in a small project and push it to GitHub with a clear README."),
]


@dataclass
class Task:
    day_start: int
    day_end: int
    skill: str
    stage: str
    activity: str


@dataclass
class SkillPlan:
    skill: str
    category: str
    priority: str
    days: int
    resources: list
    project: str


@dataclass
class Roadmap:
    total_days: int
    hours_per_day: float
    skills: list = field(default_factory=list)
    tasks: list = field(default_factory=list)
    milestones: list = field(default_factory=list)


@lru_cache(maxsize=1)
def syllabus() -> dict:
    return json.loads((DATA_DIR / "topics.json").read_text(encoding="utf-8"))


def spread(total: int, parts: int) -> list:
    base, extra = divmod(total, parts)
    return [base + (1 if i < extra else 0) for i in range(parts)]


def skill_tasks(plan, start_day: int) -> list:
    topics = syllabus().get(plan.skill, [])
    if not topics:
        tasks, day = [], start_day
        for span, (_, stage, activity) in zip(split_days(plan.days), STAGES):
            text = activity if stage != "Mini project" else f"{activity} Idea: {plan.project}"
            tasks.append(Task(day, day + span - 1, plan.skill, stage, text))
            day += span
        return tasks
    project_days = max(1, round(plan.days * 0.3))
    learn_days = plan.days - project_days
    groups = min(len(topics), learn_days)
    bundles = _chunk(topics, groups)
    tasks, day = [], start_day
    for span, bundle in zip(spread(learn_days, groups), bundles):
        tasks.append(Task(day, day + span - 1, plan.skill, "Learn", "; ".join(bundle) + ". Practice each with small exercises."))
        day += span
    tasks.append(Task(day, day + project_days - 1, plan.skill, "Mini project", f"{STAGES[2][2]} Idea: {plan.project}"))
    return tasks


def _chunk(items: list, parts: int) -> list:
    sizes = spread(len(items), parts)
    out, i = [], 0
    for size in sizes:
        out.append(items[i:i + size])
        i += size
    return out


def resources(skill_name: str) -> list:
    skill = get(skill_name)
    q = quote_plus(skill_name)
    links = [("Official docs / guide", skill.docs)] if skill and skill.docs else []
    links += [
        ("freeCodeCamp articles", f"https://www.freecodecamp.org/news/search/?query={q}"),
        ("YouTube full course", f"https://www.youtube.com/results?search_query={q}+full+course"),
        ("Free courses (Coursera audit)", f"https://www.coursera.org/search?query={q}&isFree=true"),
    ]
    return links


def order_skills(gaps: list) -> list:
    names = [g.skill for g in gaps]
    ordered = []

    def visit(name, depth=0):
        if name in ordered or depth > 5:
            return
        for pre in PREREQUISITES.get(name, []):
            if pre in names:
                visit(pre, depth + 1)
        ordered.append(name)

    for name in names:
        visit(name)
    lookup = {g.skill: g for g in gaps}
    return [lookup[n] for n in ordered]


def scaled_days(base_days: int, hours_per_day: float, known_in_category: int) -> int:
    factor = 2.0 / max(hours_per_day, 0.5)
    discount = 0.75 if known_in_category >= 2 else 0.9 if known_in_category == 1 else 1.0
    return max(3, math.ceil(base_days * factor * discount))


def split_days(days: int) -> list:
    first = max(1, round(days * STAGES[0][0]))
    second = max(1, round(days * STAGES[1][0]))
    third = days - first - second
    if third < 1:
        second -= 1 - third
        third = 1
    return [first, second, third]


def build(gaps: list, resume_skills: list, hours_per_day: float = 2, max_skills: int = 6, deadline_days: int = None) -> Roadmap:
    chosen = order_skills([g for g in gaps if not (get(g.skill) and get(g.skill).is_soft)][:max_skills])
    known_categories = [get(s).category for s in resume_skills if get(s)]
    plans = []
    for gap in chosen:
        days = scaled_days(gap.days, hours_per_day, known_categories.count(gap.category))
        plans.append(SkillPlan(gap.skill, gap.category, gap.priority, days, resources(gap.skill), PROJECTS.get(gap.category, PROJECTS["Programming"])))
    if deadline_days:
        total = sum(p.days for p in plans) + len(plans) // 2 + 3
        if total > deadline_days:
            ratio = (deadline_days - len(plans) // 2 - 3) / sum(p.days for p in plans)
            for p in plans:
                p.days = max(3, math.floor(p.days * ratio))
    roadmap = Roadmap(total_days=0, hours_per_day=hours_per_day, skills=plans)
    day = 1
    for index, plan in enumerate(plans, start=1):
        tasks = skill_tasks(plan, day)
        roadmap.tasks.extend(tasks)
        day = tasks[-1].day_end + 1
        roadmap.milestones.append((day - 1, f"{plan.skill} complete: project pushed to GitHub and added to resume."))
        if index % 2 == 0 and index != len(plans):
            roadmap.tasks.append(Task(day, day, "Revision", "Review", "Revise everything learned so far and update your notes and resume."))
            day += 1
    roadmap.tasks.append(Task(day, day + 2, "Job readiness", "Capstone", "Polish GitHub, update resume with new skills, rerun the ATS check and apply to the top matched jobs."))
    roadmap.milestones.append((day + 2, "Roadmap complete: re-upload your resume to see your new match scores."))
    roadmap.total_days = day + 2
    return roadmap
