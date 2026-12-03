from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"

NAVY, BLUE, TEAL, AMBER, RED, GREY = "#1F3A5F", "#2E86AB", "#3AAFA9", "#F2A541", "#C0392B", "#7F8C8D"
FILL = {"navy": "#DCE6F0", "blue": "#DDEFF7", "teal": "#DDF3F1", "amber": "#FDEFD9", "grey": "#EEEEEE", "red": "#F6DCDA"}


def canvas(w, h, xmax=100, ymax=100):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, edge=NAVY, fill="navy", size=9, bold=False, round_=True):
    style = "round,pad=0.3,rounding_size=1.2" if round_ else "square,pad=0.2"
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, ec=edge, fc=FILL.get(fill, fill), lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, fontweight="bold" if bold else "normal", wrap=True)
    return (x, y, w, h)


def arrow(ax, p1, p2, text="", color=NAVY, size=7.5, style="-|>", rad=0.0, offset=(0, 1.2)):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=12, color=color, lw=1.1,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p1[0] + p2[0]) / 2 + offset[0], (p1[1] + p2[1]) / 2 + offset[1], text, fontsize=size, ha="center", va="bottom",
                color="#333333", bbox=dict(fc="white", ec="none", pad=0.6))


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def architecture():
    fig, ax = canvas(10, 7.6)
    layers = [
        (78, "Input Layer", "navy", ["Resume upload\n(PDF / DOCX / TXT)", "Market & portal\nselection", "Preferences\n(role, hours/day, deadline)"]),
        (56, "Processing Layer", "blue", ["Parser &\nPII scrubbing", "Skill extractor\n(spaCy PhraseMatcher)", "Job fetcher\n(9 portals, cache)", "Embedder\n(MiniLM-L6-v2)", "TF-IDF\nvectoriser"]),
        (30, "Intelligence Layer", "teal", ["Hybrid matcher\n+ FAISS", "Skill-gap\nanalyser", "ATS\nchecker", "Roadmap\nplanner", "Clustering\n& trends", "What-if\nsimulator", "Local LLM\nassistant"]),
        (6, "Output Layer", "amber", ["Streamlit dashboard\n(7 tabs)", "PDF career guide\n(ReportLab)", "Interactive charts\n(Plotly)"]),
    ]
    for y, title, fill, items in layers:
        ax.add_patch(FancyBboxPatch((1, y), 98, 18, boxstyle="round,pad=0.2,rounding_size=1.5", ec=GREY, fc="#FAFAFA", lw=1))
        ax.text(2.5, y + 16, title, fontsize=10, fontweight="bold", color=NAVY, va="center")
        n = len(items)
        w = (94 - (n - 1) * 1.6) / n
        for i, item in enumerate(items):
            box(ax, 3 + i * (w + 1.6), y + 2, w, 11, item, fill=fill, size=7.6)
    for y in (78, 56, 30):
        arrow(ax, (50, y - 0.3), (50, y - 7.7))
    ax.text(50, 99, "Figure: Layered architecture of SkillBridge AI", ha="center", fontsize=1, color="white")
    save(fig, "architecture.png")


def wbs():
    fig, ax = canvas(12, 6.2)
    box(ax, 38, 86, 24, 9, "SkillBridge AI\nJob Recommendation &\nSkill Gap Analysis", fill="navy", size=8.5, bold=True)
    branches = [
        ("1. Planning", ["1.1 Requirements", "1.2 Literature review", "1.3 Synopsis"]),
        ("2. Data & Skills", ["2.1 Skill taxonomy", "2.2 Topic syllabus", "2.3 Resume parser"]),
        ("3. Job Fetching", ["3.1 Global APIs", "3.2 Indian portals", "3.3 Cache & dedupe"]),
        ("4. Matching", ["4.1 Embeddings", "4.2 TF-IDF", "4.3 Hybrid + FAISS"]),
        ("5. Analysis", ["5.1 Gap analysis", "5.2 ATS checker", "5.3 Roadmap & PDF"]),
        ("6. Extras & UI", ["6.1 Simulator", "6.2 Trends", "6.3 LLM assistant", "6.4 Dashboard"]),
        ("7. Testing & Docs", ["7.1 Unit tests", "7.2 Evaluation", "7.3 Report"]),
    ]
    w, gap = 12.6, 1.4
    ax.plot([w / 2 + 1, 1 + 6 * (w + gap) + w / 2], [80, 80], color=NAVY, lw=1)
    ax.plot([50, 50], [86, 80], color=NAVY, lw=1)
    for i, (title, leaves) in enumerate(branches):
        x = 1 + i * (w + gap)
        ax.plot([x + w / 2, x + w / 2], [80, 76], color=NAVY, lw=1)
        box(ax, x, 68, w, 8, title, fill="blue", size=8, bold=True)
        for j, leaf in enumerate(leaves):
            y = 56 - j * 12
            ax.plot([x + 1, x + 1, x + 2], [68, y + 4, y + 4], color=GREY, lw=0.9)
            box(ax, x + 2, y, w - 2, 8, leaf, fill="grey", size=7.2)
    save(fig, "wbs.png")


PHASES = [
    ("Requirement analysis & literature review", 1, 2),
    ("Data collection, skill taxonomy & syllabus", 2, 3),
    ("Resume parsing & skill extraction", 3, 4),
    ("Job portal fetchers & caching", 4, 5),
    ("Embeddings, TF-IDF & hybrid matching", 5, 7),
    ("Gap analysis, ATS checker & roadmap PDF", 7, 8),
    ("Clustering, simulator & LLM assistant", 8, 9),
    ("Streamlit dashboard", 8, 10),
    ("Testing & evaluation", 10, 11),
    ("Documentation & presentation", 12, 12),
]


def gantt():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    colors = [NAVY, NAVY, BLUE, BLUE, TEAL, TEAL, TEAL, AMBER, RED, GREY]
    for i, (name, start, end) in enumerate(PHASES):
        ax.barh(i, end - start + 1, left=start - 1, color=colors[i], edgecolor="white", height=0.6)
        ax.text(end + 0.1, i, f"W{start}" + (f"–W{end}" if end != start else ""), va="center", fontsize=7.5)
    ax.set_yticks(range(len(PHASES)), [p[0] for p in PHASES], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xticks(range(0, 13), [f"W{i}" if i else "" for i in range(0, 13)], fontsize=8)
    ax.set_xlim(0, 13.2)
    ax.grid(axis="x", ls=":", alpha=0.6)
    ax.set_xlabel("Week")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "gantt.png")


def pert():
    fig, ax = canvas(12, 4.6, 120, 50)
    nodes = {
        "S": (4, 25), "A": (18, 25), "B": (34, 25), "C": (50, 38), "D": (50, 12),
        "E": (68, 25), "F": (84, 38), "G": (84, 12), "H": (100, 25), "End": (115, 25),
    }
    labels = {
        "S": "Start", "A": "A\nRequirements\n2 wk", "B": "B\nData & taxonomy\n1 wk", "C": "C\nParser & skills\n1 wk",
        "D": "D\nPortal fetchers\n1 wk", "E": "E\nHybrid matching\n2 wk", "F": "F\nAnalysis features\n2 wk",
        "G": "G\nDashboard\n2 wk", "H": "H\nTesting\n1 wk", "End": "I\nDocs\n1 wk",
    }
    edges = [("S", "A"), ("A", "B"), ("B", "C"), ("B", "D"), ("C", "E"), ("D", "E"), ("E", "F"), ("E", "G"), ("F", "H"), ("G", "H"), ("H", "End")]
    critical = {("S", "A"), ("A", "B"), ("B", "C"), ("C", "E"), ("E", "F"), ("F", "H"), ("H", "End")}
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        arrow(ax, (x1 + 5, y1), (x2 - 5, y2), color=RED if (a, b) in critical else GREY)
    for k, (x, y) in nodes.items():
        crit = k in {"S", "A", "B", "C", "E", "F", "H", "End"}
        ax.add_patch(Ellipse((x, y), 11, 11, ec=RED if crit else NAVY, fc=FILL["red"] if crit else FILL["blue"], lw=1.4))
        ax.text(x, y, labels[k], ha="center", va="center", fontsize=6.8)
    ax.text(60, 2, "Critical path (red): A → B → C → E → F → H → I  =  2+1+1+2+2+1+1 = 10 weeks of work (12 calendar weeks with overlap and review)",
            ha="center", fontsize=8, color=RED)
    save(fig, "pert.png")


def dfd0():
    fig, ax = canvas(10, 4.6, 100, 50)
    ax.add_patch(Ellipse((50, 25), 30, 22, ec=NAVY, fc=FILL["navy"], lw=1.6))
    ax.text(50, 25, "0.0\nSkillBridge AI\nSystem", ha="center", va="center", fontsize=10, fontweight="bold")
    box(ax, 2, 19, 16, 12, "Job Seeker", fill="amber", round_=False, size=10, bold=True)
    box(ax, 82, 33, 16, 12, "Job Portals\n(9 sources)", fill="teal", round_=False, size=9, bold=True)
    box(ax, 82, 5, 16, 12, "Hugging Face\nModel Hub", fill="grey", round_=False, size=9, bold=True)
    arrow(ax, (18.5, 28), (35, 28), "resume, preferences")
    arrow(ax, (35, 22), (18.5, 22), "matches, gaps, ATS,\nPDF guide", offset=(0, -7))
    arrow(ax, (64, 31), (81.5, 38), "search keywords", offset=(-2, 1))
    arrow(ax, (81.5, 35), (65, 27), "job listings", offset=(4, -5))
    arrow(ax, (81.5, 11), (64, 19), "model weights", offset=(2, -5))
    save(fig, "dfd0.png")


def dfd1():
    fig, ax = canvas(12, 7.4, 120, 74)
    procs = {
        "1": (12, 58, "1.0\nParse resume\n& scrub PII"), "2": (40, 58, "2.0\nExtract\nskills"),
        "3": (70, 58, "3.0\nFetch & enrich\njobs"), "4": (40, 32, "4.0\nMatch &\nrank jobs"),
        "5": (70, 32, "5.0\nAnalyse\nskill gaps"), "6": (100, 32, "6.0\nBuild roadmap\n& PDF"),
        "7": (12, 32, "7.0\nATS\ncheck"), "8": (70, 8, "8.0\nTrends &\nsimulation"),
    }
    for k, (x, y, t) in procs.items():
        ax.add_patch(Ellipse((x, y), 18, 13, ec=NAVY, fc=FILL["blue"], lw=1.3))
        ax.text(x, y, t, ha="center", va="center", fontsize=7.6)
    box(ax, 0.5, 66, 13, 6, "Job Seeker", fill="amber", round_=False, size=8.5, bold=True)
    box(ax, 104, 66, 15, 6, "Job Portals", fill="teal", round_=False, size=8.5, bold=True)
    stores = [(26, 44, "D1  Skill taxonomy (skills.json)"), (84, 44, "D2  Job cache (.cache/jobs)"), (96, 18, "D3  Topic syllabus (topics.json)")]
    stores[2] = (94, 18, stores[2][2])
    for x, y, t in stores:
        ax.plot([x - 11, x + 11], [y + 2.2, y + 2.2], color=NAVY, lw=1)
        ax.plot([x - 11, x + 11], [y - 2.2, y - 2.2], color=NAVY, lw=1)
        ax.text(x, y, t, ha="center", va="center", fontsize=7.4)
    a = lambda p, q, t="", **k: arrow(ax, p, q, t, size=6.8, **k)
    a((7, 66), (10, 64.5), "")
    ax.text(14.5, 65.5, "resume file", fontsize=6.8)
    a((21, 58), (31, 58), "clean text")
    a((49, 58), (61, 58), "top skills")
    a((111, 66), (79, 60), "listings", offset=(6, 0))
    a((40, 51.5), (40, 38.5), "resume skills")
    a((62, 54), (48, 36), "enriched jobs", offset=(0, 0))
    a((49, 32), (61, 32), "ranked matches")
    a((79, 32), (91, 32), "gaps")
    a((31, 32), (21, 32), "target keywords")
    a((70, 25.5), (70, 14.5), "jobs, vectors", offset=(7, -1))
    a((33, 46.5), (38, 52), "", style="<|-|>")
    a((78, 46.5), (72, 52), "", style="<|-|>")
    a((97, 21), (100, 25.5), "")
    box(ax, 3, 2, 18, 6, "Job Seeker *", fill="amber", round_=False, size=8.5, bold=True)
    box(ax, 99, 2, 18, 6, "Job Seeker *", fill="amber", round_=False, size=8.5, bold=True)
    a((12, 25.5), (12, 8.6), "ATS report", offset=(6, -1))
    a((106, 25.5), (108, 8.6), "PDF guide", offset=(7, -2))
    a((79, 8), (98.4, 5), "insights, simulation", offset=(0, 0.5))
    ax.text(60, 0.2, "* duplicate of the external entity Job Seeker", fontsize=6.5, color=GREY, ha="center")
    save(fig, "dfd1.png")


def usecase():
    fig, ax = canvas(10, 7.4, 100, 74)
    ax.add_patch(FancyBboxPatch((22, 2), 56, 70, boxstyle="round,pad=0.3,rounding_size=2", ec=NAVY, fc="#FBFBFB", lw=1.3))
    ax.text(50, 69, "SkillBridge AI", ha="center", fontsize=11, fontweight="bold", color=NAVY)

    def actor(x, y, name):
        ax.add_patch(Ellipse((x, y + 6), 3.2, 3.6, ec="black", fc="white", lw=1.2))
        ax.plot([x, x], [y + 4.2, y - 1], color="black", lw=1.2)
        ax.plot([x - 3, x + 3], [y + 2.5, y + 2.5], color="black", lw=1.2)
        ax.plot([x, x - 2.5], [y - 1, y - 5], color="black", lw=1.2)
        ax.plot([x, x + 2.5], [y - 1, y - 5], color="black", lw=1.2)
        ax.text(x, y - 8, name, ha="center", fontsize=9, fontweight="bold")

    actor(9, 38, "Job Seeker")
    actor(91, 50, "Job Portals")
    actor(91, 18, "HF Models")
    cases = ["Upload resume", "Choose market & portals", "View ranked job matches", "View skill-gap report",
             "Download PDF learning guide", "Check ATS score", "Simulate new skills", "Explore market insights",
             "Generate interview questions", "Improve resume bullets", "Draft cover letter"]
    for i, c in enumerate(cases):
        y = 63 - i * 5.6
        ax.add_patch(Ellipse((50, y), 34, 4.6, ec=NAVY, fc=FILL["blue"], lw=1))
        ax.text(50, y, c, ha="center", va="center", fontsize=8)
        ax.plot([12, 33], [40, y], color=GREY, lw=0.7)
    for i in (2, 3, 7):
        ax.plot([67, 88], [63 - i * 5.6, 52], color=GREY, lw=0.7, ls="--")
    for i in (8, 9, 10):
        ax.plot([67, 88], [63 - i * 5.6, 20], color=GREY, lw=0.7, ls="--")
    save(fig, "usecase.png")


def sequence():
    fig, ax = canvas(12, 7.6, 120, 76)
    lanes = ["Job Seeker", "Streamlit UI", "Pipeline", "Parser &\nSkills", "Fetcher", "Job Portals", "Matcher\n(FAISS)", "Gap / ATS /\nTrends"]
    xs = [7 + i * 15 for i in range(len(lanes))]
    for x, name in zip(xs, lanes):
        box(ax, x - 6.5, 68, 13, 6, name, fill="navy", size=7.6, bold=True)
        ax.plot([x, x], [68, 2], color=GREY, lw=0.9, ls="--")
    msgs = [
        (0, 1, "upload resume, Analyze"), (1, 2, "run(file, portals)"), (2, 3, "parse_resume()"), (3, 2, "Resume, skills"),
        (2, 4, "fetch_jobs(keywords)"), (4, 5, "search(keyword) ×N"), (5, 4, "listings"), (4, 3, "enrich(job)"),
        (4, 2, "jobs (deduplicated)"), (2, 6, "Matcher(jobs).rank()"), (6, 2, "ranked matches"),
        (2, 7, "analyze(), evaluate(), cluster_jobs()"), (7, 2, "gaps, ATS report, clusters"), (2, 1, "Analysis"), (1, 0, "tabs: matches, gaps, guide …"),
    ]
    y = 64
    for a, b, text in msgs:
        ret = b < a and a not in (4,)
        arrow(ax, (xs[a], y), (xs[b], y), text, color=GREY if b < a else NAVY, size=6.8, offset=(0, 0.3))
        y -= 4.1
    save(fig, "sequence.png")


def entity(ax, x, y, name, attrs, w=19, fill="blue"):
    h = 3.4 + 2.6 * len(attrs)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="square,pad=0", ec=NAVY, fc="white", lw=1.2))
    ax.add_patch(FancyBboxPatch((x, y - 3.4), w, 3.4, boxstyle="square,pad=0", ec=NAVY, fc=FILL[fill], lw=1.2))
    ax.text(x + w / 2, y - 1.7, name, ha="center", va="center", fontsize=8.5, fontweight="bold")
    for i, a in enumerate(attrs):
        ax.text(x + 0.8, y - 5.2 - i * 2.6, a, fontsize=6.9, va="center")
    return x, y, w, h


def er():
    fig, ax = canvas(12, 8, 120, 80)
    entity(ax, 2, 78, "RESUME", ["PK resume_id", "raw_text", "clean_text", "sections", "years_experience", "has_email / has_phone"])
    entity(ax, 2, 40, "SKILL", ["PK name", "category", "days", "docs_url", "aliases[]"], fill="teal")
    entity(ax, 50, 78, "JOB", ["PK key (title|company)", "title, company", "url, source", "location, salary", "experience, posted", "description, remote"])
    entity(ax, 98, 78, "PORTAL", ["PK name", "region", "homepage"], fill="teal")
    entity(ax, 50, 40, "MATCH_RESULT", ["PK resume_id + job_key", "score", "embedding, tfidf", "overlap", "matched[], missing[]"], fill="amber")
    entity(ax, 98, 46, "SKILL_GAP", ["PK resume_id + skill", "demand", "jobs", "must_have", "priority"], fill="amber")
    entity(ax, 98, 22, "ROADMAP_TASK", ["PK roadmap_id + day_start", "day_end", "skill", "stage", "activity"], fill="grey")
    entity(ax, 50, 14, "TOPIC", ["PK skill + order", "topic_text"], fill="grey")
    rel = lambda p, q, t: arrow(ax, p, q, t, style="-", size=6.8)
    rel((12, 58.6), (12, 40), "HAS  (M:N)")
    rel((21, 70), (50, 70), "")
    ax.text(30, 71, "evaluated against (M:N)", fontsize=6.8)
    rel((69, 70), (98, 70), "")
    ax.text(77, 71, "posted on (N:1)", fontsize=6.8)
    rel((59.5, 58.6), (59.5, 40), "produces (1:N)")
    rel((21, 33), (50, 33), "")
    ax.text(31, 34, "missing (M:N)", fontsize=6.8)
    rel((69, 33), (98, 36), "")
    ax.text(77, 35.8, "aggregated into", fontsize=6.8)
    rel((107.5, 30), (107.5, 22), "")
    ax.text(108.5, 26, "planned as (1:N)", fontsize=6.8)
    rel((21, 28), (50, 10), "")
    ax.text(30, 17, "syllabus (1:N)", fontsize=6.8)
    save(fig, "er.png")


def structure_chart():
    fig, ax = canvas(12, 5.6, 120, 56)
    box(ax, 48, 46, 24, 7, "app.py  main()", fill="navy", bold=True)
    mids = [("sidebar()", 2), ("pipeline.run()", 22), ("tab_matches / tab_gaps", 42), ("tab_guide()", 62), ("tab_ats / tab_simulator", 80), ("tab_market / tab_assistant", 100)]
    for name, x in mids:
        box(ax, x, 30, 17, 7, name, fill="blue", size=7.4)
        arrow(ax, (60, 46), (x + 8.5, 37.3), style="-|>")
    leaves = [
        (22, ["parse_resume", "extract_skills", "fetch_jobs", "Matcher.rank", "analyze", "ats.evaluate", "cluster_jobs"]),
        (62, ["roadmap.build", "build_pdf"]),
        (80, ["ats.evaluate", "simulate", "best_next_skills"]),
        (100, ["radar", "career_paths", "interview_questions", "improve_bullet", "cover_letter"]),
    ]
    for parent, names in leaves:
        for i, n in enumerate(names):
            col, row = i % 2, i // 2
            x = parent - 4 + col * 10.5 if len(names) > 1 else parent
            y = 19 - row * 6
            box(ax, x, y, 9.8, 4.2, n, fill="grey", size=6)
            arrow(ax, (parent + 8.5, 30), (x + 4.9, y + 4.5), color=GREY)
    save(fig, "structure_chart.png")


def class_diagram():
    fig, ax = canvas(12.5, 8.4, 125, 84)

    def cls(x, y, name, attrs, methods, w=22, fill="blue"):
        h = 3.4 + 2.4 * len(attrs) + 2.4 * len(methods) + 1
        ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="square,pad=0", ec=NAVY, fc="white", lw=1.1))
        ax.add_patch(FancyBboxPatch((x, y - 3.4), w, 3.4, boxstyle="square,pad=0", ec=NAVY, fc=FILL[fill], lw=1.1))
        ax.text(x + w / 2, y - 1.7, name, ha="center", va="center", fontsize=8.2, fontweight="bold")
        for i, a in enumerate(attrs):
            ax.text(x + 0.7, y - 5 - i * 2.4, a, fontsize=6.4, va="center")
        sep = y - 3.4 - 2.4 * len(attrs) - 0.5
        ax.plot([x, x + w], [sep, sep], color=NAVY, lw=0.8)
        for i, m in enumerate(methods):
            ax.text(x + 0.7, sep - 1.6 - i * 2.4, m, fontsize=6.4, va="center", color="#1F3A5F")
        return x, y, w, h

    cls(1, 82, "Portal", ["name, region, homepage", "session"], ["get(url, **params)", "search(keyword, limit)"], fill="teal")
    ax.text(1, 61, "9 subclasses:\nInternshala, Shine, Freshersworld,\nCutshort, Remotive, Arbeitnow,\nRemoteOK, Jobicy, Himalayas", fontsize=6.2, color=GREY, va="top")
    arrow(ax, (12, 62), (12, 67.6), "", style="-|>", color=GREY)
    cls(27, 82, "Job", ["title, company, url, source", "location, salary, experience", "skills[], core[]", "posted, remote"], ["key, text", "to_dict()"])
    cls(53, 82, "Resume", ["raw, clean", "sections{}", "links[], years_experience"], ["word_count"])
    cls(79, 82, "Skill", ["name, category", "days, docs, aliases"], ["is_soft"], fill="teal")
    cls(103, 82, "Analysis", ["resume, skills, matches", "gaps, ats, clusters", "matcher, vector"], ["target_role"], fill="amber")
    cls(27, 52, "Matcher", ["jobs[], weights", "vectors, index (FAISS)", "vectorizer, job_tfidf"], ["similarities(text)", "rank(text, skills)"], fill="amber")
    cls(53, 52, "Match", ["job, score", "embedding, tfidf, overlap", "matched[], missing[]"], ["percent"])
    cls(79, 52, "SkillGap", ["skill, category, demand", "jobs, must_have", "days, docs"], ["priority"])
    cls(103, 52, "ATSReport", ["score, checks[]", "suggestions[]", "keywords_found/missing", "weak_bullets[]"], [])
    cls(1, 40, "Cluster", ["label, size", "centroid, members[]", "top_skills[]"], [])
    cls(53, 24, "Roadmap", ["total_days, hours_per_day", "skills[SkillPlan]", "tasks[Task]", "milestones[]"], [], fill="amber")
    cls(79, 24, "SkillPlan", ["skill, category, priority", "days, resources[], project"], [])
    cls(103, 24, "Task", ["day_start, day_end", "skill, stage, activity"], [])
    cls(27, 24, "Simulation", ["added[], avg_before/after", "strong_before/after", "changes[]"], ["gain"])
    links = [((23, 76), (27, 76), "1..*"), ((38, 61), (38, 52), "indexes"), ((49, 47), (53, 47), "creates"),
             ((64, 61), (64, 52), "references"), ((75, 47), (79, 47), "aggregated"), ((90, 69), (90, 52), "is-a gap of"),
             ((75, 18), (79, 18), "1..*"), ((101, 18), (103, 18), "1..*"), ((114, 69), (114, 52), "holds")]
    for p, q, t in links:
        arrow(ax, p, q, t, style="-", size=6, color=GREY, offset=(0, 0.3))
    save(fig, "class_diagram.png")


def evaluation():
    import json
    data = json.loads((OUT.parents[1] / "samples" / "evaluation.json").read_text())["mean"]
    names = list(data)
    metrics = [("p5", "Precision@5"), ("p10", "Precision@10"), ("ndcg10", "NDCG@10")]
    colors = [GREY, BLUE, TEAL]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    width = 0.26
    for i, (key, label) in enumerate(metrics):
        xs = [n + (i - 1) * width for n in range(len(names))]
        values = [data[n][key] for n in names]
        ax.bar(xs, values, width, label=label, color=colors[i])
        for x, v in zip(xs, values):
            ax.text(x, v + 0.01, f"{v:.2f}", ha="center", fontsize=7)
    ax.set_xticks(range(len(names)), names, fontsize=8.5)
    ax.set_ylim(0.5, 1.08)
    ax.set_ylabel("Score (mean of 3 resumes)", fontsize=8.5)
    ax.legend(fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "evaluation.png")


if __name__ == "__main__":
    for f in (architecture, wbs, gantt, pert, dfd0, dfd1, usecase, sequence, er, structure_chart, class_diagram, evaluation):
        f()
    print(sorted(p.name for p in OUT.iterdir()))
