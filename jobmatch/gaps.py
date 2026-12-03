from collections import defaultdict
from dataclasses import dataclass

from .skills import category_of, get


@dataclass
class SkillGap:
    skill: str
    category: str
    demand: float
    jobs: int
    must_have: bool
    days: int
    docs: str

    @property
    def priority(self) -> str:
        if self.must_have and self.demand >= 0.25:
            return "Critical"
        if self.must_have or self.demand >= 0.2:
            return "High"
        return "Medium"


def split_job_gap(match) -> tuple:
    must = [s for s in match.missing if s in match.job.core]
    nice = [s for s in match.missing if s not in match.job.core]
    return must, nice


def analyze(matches: list, top_k: int = 20) -> list:
    pool = matches[:top_k]
    total_weight = sum(m.score for m in pool) or 1.0
    weight = defaultdict(float)
    count = defaultdict(int)
    must_votes = defaultdict(int)
    for match in pool:
        for skill in match.missing:
            weight[skill] += match.score
            count[skill] += 1
            must_votes[skill] += skill in match.job.core
    gaps = []
    for skill_name, w in weight.items():
        skill = get(skill_name)
        gaps.append(SkillGap(
            skill=skill_name,
            category=category_of(skill_name),
            demand=round(w / total_weight, 3),
            jobs=count[skill_name],
            must_have=must_votes[skill_name] * 2 >= count[skill_name],
            days=skill.days if skill else 14,
            docs=skill.docs if skill else "",
        ))
    gaps.sort(key=lambda g: (g.must_have, g.demand), reverse=True)
    return gaps


def strengths(matches: list, top_k: int = 20) -> list:
    tally = defaultdict(int)
    for match in matches[:top_k]:
        for skill in match.matched:
            tally[skill] += 1
    return sorted(tally, key=tally.get, reverse=True)


def improvement_areas(gaps: list, resume, ats_report=None) -> list:
    areas = []
    by_category = defaultdict(list)
    for gap in gaps[:12]:
        by_category[gap.category].append(gap.skill)
    for category, names in sorted(by_category.items(), key=lambda kv: -len(kv[1])):
        areas.append(f"Strengthen your {category} profile: {', '.join(names[:4])} keep showing up in roles that fit you.")
    if "projects" not in resume.sections:
        areas.append("Add a Projects section with 2-3 projects that use the skills employers are asking for.")
    if resume.years_experience < 1:
        areas.append("Get hands-on proof of work: internships, open-source contributions or freelance gigs carry weight for fresher roles.")
    if "certifications" not in resume.sections:
        areas.append("A free certification in your top gap skill gives recruiters a quick signal that you've closed it.")
    if ats_report and ats_report.score < 70:
        areas.append(f"Your ATS score is {ats_report.score}/100; fixing the formatting issues in the ATS tab will get more resumes past filters.")
    return areas
