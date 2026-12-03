from datetime import date, timedelta
from html import escape
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PRIMARY = colors.HexColor("#1F3A5F")
ACCENT = colors.HexColor("#2E86AB")
LIGHT = colors.HexColor("#EEF4F8")
PRIORITY_COLORS = {"Critical": "#C0392B", "High": "#D68910", "Medium": "#2E86AB"}

base = getSampleStyleSheet()
STYLES = {
    "title": ParagraphStyle("title", parent=base["Title"], fontSize=26, textColor=PRIMARY, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontSize=12, textColor=colors.grey, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", parent=base["Heading1"], fontSize=16, textColor=PRIMARY, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", parent=base["Heading2"], fontSize=12, textColor=ACCENT, spaceBefore=8, spaceAfter=4),
    "body": ParagraphStyle("body", parent=base["BodyText"], fontSize=9.5, leading=13),
    "cell": ParagraphStyle("cell", parent=base["BodyText"], fontSize=8.5, leading=11),
    "metric": ParagraphStyle("metric", parent=base["Normal"], fontSize=20, textColor=PRIMARY, alignment=TA_CENTER, leading=24),
    "label": ParagraphStyle("label", parent=base["Normal"], fontSize=8, textColor=colors.grey, alignment=TA_CENTER),
}


def clean(text) -> str:
    return escape(str(text).replace("₹", "INR ").replace("–", "-").replace("—", "-").replace("’", "'"))


def p(text, style="body") -> Paragraph:
    return Paragraph(text, STYLES[style])


def table(rows, widths, header=True) -> Table:
    data = [[c if isinstance(c, Paragraph) else p(clean(c), "cell") for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#C8D6E0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), PRIMARY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
        for cell in data[0]:
            cell.style = ParagraphStyle("hdr", parent=STYLES["cell"], textColor=colors.white, fontName="Helvetica-Bold")
    t.setStyle(TableStyle(style))
    return t


def _metrics(items) -> Table:
    cells = [[p(clean(v), "metric") for _, v in items], [p(clean(k), "label") for k, _ in items]]
    t = Table(cells, colWidths=[170 * mm / len(items)] * len(items))
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, ACCENT),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#C8D6E0")),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(20 * mm, 10 * mm, "AI Job Recommendation & Skill Gap Analysis - Personal Career Guide")
    canvas.drawRightString(190 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(*, target_role, resume_skills, matches, gaps, areas, roadmap, ats_report, start: date = None) -> bytes:
    start = start or date.today()
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                            title="Career Growth Guide", author="AI Job Recommendation System")
    story = [
        Spacer(1, 30 * mm),
        p("Career Growth Guide", "title"),
        p(f"Personal skill-gap analysis and {roadmap.total_days}-day learning roadmap", "subtitle"),
        Spacer(1, 4 * mm),
        p(f"Target direction: <b>{clean(target_role)}</b> &nbsp;|&nbsp; Generated {start.strftime('%d %b %Y')}", "subtitle"),
        Spacer(1, 12 * mm),
        _metrics([
            ("Skills detected", len(resume_skills)),
            ("Best match", f"{matches[0].percent}%" if matches else "-"),
            ("ATS score", f"{ats_report.score}/100"),
            ("Plan length", f"{roadmap.total_days} days"),
        ]),
        Spacer(1, 10 * mm),
        p("How to use this guide", "h2"),
        p(f"Study about <b>{roadmap.hours_per_day:g} hours a day</b>. Follow the day-by-day plan in order: skills are sequenced so "
          "prerequisites come first. Finish each skill with its mini project, push it to GitHub and add it to your resume. "
          "When the plan is done, upload your updated resume again to see how much your match scores improved."),
        p("Your current strengths", "h2"),
        p(clean(", ".join(resume_skills[:25]) or "No skills detected yet.")),
        PageBreak(),
        p("1. Best-fit jobs right now", "h1"),
    ]
    rows = [["#", "Role", "Company", "Portal", "Match", "Missing must-haves"]]
    for i, m in enumerate(matches[:10], start=1):
        must = [s for s in m.missing if s in m.job.core]
        rows.append([i, m.job.title, m.job.company, m.job.source, f"{m.percent}%", ", ".join(must[:4]) or "None"])
    story += [table(rows, [8 * mm, 50 * mm, 35 * mm, 22 * mm, 14 * mm, 41 * mm]), Spacer(1, 6 * mm)]

    story.append(p("2. Skill gaps ranked by market demand", "h1"))
    story.append(p("Demand is the share of your best-matching jobs that ask for the skill, weighted by how well each job fits you."))
    rows = [["Skill", "Category", "Priority", "Demand", "Jobs asking", "Base study days"]]
    for g in gaps[:15]:
        badge = p(f'<font color="{PRIORITY_COLORS[g.priority]}"><b>{g.priority}</b></font>', "cell")
        rows.append([g.skill, g.category, badge, f"{round(g.demand * 100)}%", g.jobs, g.days])
    story += [table(rows, [40 * mm, 32 * mm, 20 * mm, 18 * mm, 22 * mm, 38 * mm]), Spacer(1, 6 * mm)]

    story.append(p("3. Areas to improve", "h1"))
    story += [p(f"&bull; {clean(a)}") for a in areas]
    story.append(PageBreak())

    story.append(p(f"4. Your {roadmap.total_days}-day learning roadmap", "h1"))
    rows = [["Skill", "Priority", "Days", "Why it matters"]]
    lookup = {g.skill: g for g in gaps}
    for plan in roadmap.skills:
        g = lookup.get(plan.skill)
        why = f"Asked by {g.jobs} of your top matches" if g else "Prerequisite for a gap skill"
        rows.append([plan.skill, plan.priority, plan.days, why])
    story += [table(rows, [45 * mm, 25 * mm, 18 * mm, 82 * mm]), Spacer(1, 5 * mm)]

    story.append(p("Day-by-day plan", "h2"))
    rows = [["Days", "Dates", "Skill", "Stage", "What to do"]]
    for t in roadmap.tasks:
        days = f"Day {t.day_start}" if t.day_start == t.day_end else f"Day {t.day_start}-{t.day_end}"
        d1, d2 = start + timedelta(days=t.day_start - 1), start + timedelta(days=t.day_end - 1)
        dates = d1.strftime("%d %b") if d1 == d2 else f"{d1.strftime('%d %b')} - {d2.strftime('%d %b')}"
        rows.append([days, dates, t.skill, t.stage, t.activity])
    story += [table(rows, [20 * mm, 26 * mm, 28 * mm, 24 * mm, 72 * mm]), Spacer(1, 5 * mm)]

    story.append(KeepTogether([
        p("Milestones", "h2"),
        table([["By day", "Milestone"]] + [[f"Day {d}", text] for d, text in roadmap.milestones], [25 * mm, 145 * mm]),
    ]))
    story.append(PageBreak())

    story.append(p("5. Free learning resources", "h1"))
    for plan in roadmap.skills:
        links = "<br/>".join(f'&bull; {clean(name)}: <link href="{clean(url)}" color="#2E86AB">{clean(url)}</link>' for name, url in plan.resources)
        story.append(KeepTogether([p(clean(plan.skill), "h2"), p(links), p(f"<b>Project idea:</b> {clean(plan.project)}")]))

    story.append(p("6. Resume (ATS) fixes", "h1"))
    story.append(p(f"Current ATS score: <b>{ats_report.score}/100</b>"))
    rows = [["Check", "Score", "Notes"]]
    for c in ats_report.checks:
        rows.append([c.name, f"{c.score:g}/{c.max_score:g}", " ".join(c.notes) or "Looks good"])
    story.append(table(rows, [40 * mm, 18 * mm, 112 * mm]))

    story.append(p("7. Weekly routine that works", "h1"))
    for tip in [
        "Study in focused 50-minute blocks with 10-minute breaks; keep one rest day each week.",
        "Write short notes in your own words after each session; they double as interview revision.",
        "Commit code to GitHub every study day: a green contribution graph is visible proof of consistency.",
        "Spend 20 minutes a day on aptitude or DSA practice if you are targeting campus or product-company roles.",
        "Every Sunday, apply to 3-5 matched jobs and track responses to see which skills recruiters respond to.",
    ]:
        story.append(p(f"&bull; {tip}"))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()
