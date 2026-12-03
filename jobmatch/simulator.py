from dataclasses import dataclass, field


@dataclass
class Simulation:
    added: list
    avg_before: float
    avg_after: float
    strong_before: int
    strong_after: int
    changes: list = field(default_factory=list)

    @property
    def gain(self) -> float:
        return round((self.avg_after - self.avg_before) * 100, 1)


def _augment(resume_text: str, added: list) -> str:
    return f"{resume_text}\nSkills: {', '.join(added)}" if added else resume_text


def simulate(matcher, resume_text: str, resume_skills: list, added: list, base_matches: list,
             top: int = 10, threshold: float = 0.6) -> Simulation:
    after = matcher.rank(_augment(resume_text, added), list(dict.fromkeys(resume_skills + added)))
    before_scores = {m.job.key: m.score for m in base_matches}
    changes = [(m.job, before_scores.get(m.job.key, 0.0), m.score) for m in after[:top]]
    avg = lambda ms: sum(m.score for m in ms[:top]) / max(min(top, len(ms)), 1)
    return Simulation(
        added=added,
        avg_before=avg(base_matches),
        avg_after=avg(after),
        strong_before=sum(m.score >= threshold for m in base_matches),
        strong_after=sum(m.score >= threshold for m in after),
        changes=changes,
    )


def best_next_skills(matcher, resume_text: str, resume_skills: list, gaps: list, base_matches: list, candidates: int = 8) -> list:
    results = []
    for gap in gaps[:candidates]:
        sim = simulate(matcher, resume_text, resume_skills, [gap.skill], base_matches)
        results.append((gap.skill, sim.gain, sim.strong_after - sim.strong_before))
    results.sort(key=lambda r: (r[1], r[2]), reverse=True)
    return results
