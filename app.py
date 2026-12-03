import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from jobmatch import ats, generator, pipeline, roadmap
from jobmatch.ats import bullets
from jobmatch.gaps import split_job_gap
from jobmatch.portals import PORTALS
from jobmatch.report import build_pdf
from jobmatch.simulator import best_next_skills, simulate
from jobmatch.trends import career_paths, fit, radar, rising_skills, skill_demand

st.set_page_config(page_title="SkillBridge AI", page_icon="🎯", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem;}
    .chip {display:inline-block; padding:2px 10px; margin:2px; border-radius:12px; font-size:0.8rem;}
    .have {background:#d4edda; color:#155724;}
    .miss {background:#f8d7da; color:#721c24;}
    .nice {background:#fff3cd; color:#856404;}
    .job-title {font-size:1.1rem; font-weight:600; margin-bottom:0;}
    .muted {color:#6c757d; font-size:0.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def chips(items, kind):
    return " ".join(f'<span class="chip {kind}">{s}</span>' for s in items)


@st.cache_resource(show_spinner=False)
def warm_models():
    from jobmatch.embeddings import model
    model()
    return True


def sidebar():
    st.sidebar.title("🎯 SkillBridge AI")
    st.sidebar.caption("Job matching, skill gaps and a personal learning plan from your resume.")
    upload = st.sidebar.file_uploader("Upload your resume", type=["pdf", "docx", "txt"])
    region = st.sidebar.radio("Job market", ["India + Global", "India only", "Global remote"], horizontal=False)
    region_map = {"India only": {"India"}, "Global remote": {"Global"}, "India + Global": {"India", "Global"}}
    available = [p for p in PORTALS if p.region in region_map[region]]
    chosen = st.sidebar.multiselect(
        "Job portals", [p.name for p in available], default=[p.name for p in available],
        help="Jobs are searched only on these supported portals.",
    )
    role = st.sidebar.text_input("Preferred role (optional)", placeholder="e.g. Data Analyst")
    st.sidebar.divider()
    hours = st.sidebar.slider("Study hours per day", 0.5, 8.0, 2.0, 0.5)
    deadline = st.sidebar.number_input("Finish plan within (days, 0 = no limit)", 0, 365, 0, 15)
    go_clicked = st.sidebar.button("Analyze my resume", type="primary", use_container_width=True, disabled=not upload)
    portals = [p for p in available if p.name in chosen]
    return upload, portals, role.strip(), hours, deadline or None, go_clicked


def landing():
    st.title("Find jobs that fit you, and learn what's missing")
    st.write("Upload your resume in the sidebar. Everything runs locally with open-source Hugging Face models.")
    cols = st.columns(4)
    for col, (icon, title, text) in zip(cols, [
        ("🔎", "Live job matching", "Searches Indian and global job portals for roles that fit your skills."),
        ("🧩", "Skill gap analysis", "Shows what's missing, ranked by how many employers ask for it."),
        ("📘", "PDF study plan", "A day-by-day roadmap with free resources and project ideas."),
        ("✅", "ATS checker", "Scores your resume the way applicant tracking systems read it."),
    ]):
        col.markdown(f"### {icon}\n**{title}**\n\n{text}")


def tab_matches(a):
    st.subheader(f"Top matches from {len(a.matcher.jobs)} live jobs")
    st.caption("Searched for: " + ", ".join(a.keywords) + " · " + " · ".join(f"{k}: {v}" for k, v in a.status.items()))
    c1, c2, c3 = st.columns(3)
    sources = sorted({m.job.source for m in a.matches})
    source = c1.multiselect("Portal", sources, default=sources)
    remote_only = c2.toggle("Remote only")
    minimum = c3.slider("Minimum match %", 0, 100, 30)
    shown = [m for m in a.matches if m.job.source in source and m.percent >= minimum and (m.job.remote or not remote_only)]
    if not shown:
        st.info("No jobs match these filters.")
    for m in shown[:25]:
        must, nice = split_job_gap(m)
        with st.container(border=True):
            left, right = st.columns([5, 1])
            left.markdown(f'<p class="job-title">{m.job.title}</p><span class="muted">{m.job.company} · {m.job.location or "—"} · {m.job.source}'
                          f'{" · " + m.job.salary if m.job.salary else ""}{" · " + m.job.experience if m.job.experience else ""}'
                          f'{" · " + m.job.posted if m.job.posted else ""}</span>', unsafe_allow_html=True)
            right.metric("Match", f"{m.percent}%")
            if m.matched:
                left.markdown("You have: " + chips(m.matched[:10], "have"), unsafe_allow_html=True)
            if must:
                left.markdown("Must-have gaps: " + chips(must[:8], "miss"), unsafe_allow_html=True)
            if nice:
                left.markdown("Nice to have: " + chips(nice[:8], "nice"), unsafe_allow_html=True)
            overlap = f"{round(m.overlap * 100)}%" if m.overlap is not None else "n/a"
            left.caption(f"Meaning {round(m.embedding * 100)}% · Keywords {round(m.tfidf * 100)}% · Skills {overlap}")
            right.link_button("Apply", m.job.url, use_container_width=True)


def tab_gaps(a):
    st.subheader("Where you stand")
    c1, c2, c3 = st.columns(3)
    c1.metric("Skills detected", len(a.skills))
    c2.metric("Gap skills", len(a.gaps))
    c3.metric("Estimated experience", f"{a.resume.years_experience:g} yrs")
    st.markdown("**Your skills:** " + chips(a.skills, "have"), unsafe_allow_html=True)
    if a.gaps:
        df = pd.DataFrame([{"Skill": g.skill, "Demand %": round(g.demand * 100), "Priority": g.priority, "Category": g.category,
                            "Jobs asking": g.jobs, "Study days": g.days} for g in a.gaps[:15]])
        fig = px.bar(df.sort_values("Demand %"), x="Demand %", y="Skill", color="Priority", orientation="h",
                     color_discrete_map={"Critical": "#C0392B", "High": "#D68910", "Medium": "#2E86AB"}, height=460)
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df, hide_index=True, use_container_width=True)
    st.subheader("Areas to improve")
    for area in a.areas:
        st.markdown(f"- {area}")


def tab_guide(a, hours, deadline):
    plan = roadmap.build(a.gaps, a.skills, hours_per_day=hours, deadline_days=deadline)
    st.subheader(f"Your {plan.total_days}-day learning plan at {hours:g} h/day")
    if not plan.skills:
        st.success("No major gaps found for your top matches. Focus on projects and interview prep.")
    rows = [{"Skill": t.skill, "Stage": t.stage, "Start": pd.Timestamp.today().normalize() + pd.Timedelta(days=t.day_start - 1),
             "Finish": pd.Timestamp.today().normalize() + pd.Timedelta(days=t.day_end)} for t in plan.tasks]
    if rows:
        fig = px.timeline(pd.DataFrame(rows), x_start="Start", x_end="Finish", y="Skill", color="Stage", height=380)
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)
    for s in plan.skills:
        with st.expander(f"{s.skill} · {s.days} days · {s.priority}"):
            for name, url in s.resources:
                st.markdown(f"- [{name}]({url})")
            st.markdown(f"**Project idea:** {s.project}")
    pdf = build_pdf(target_role=a.target_role, resume_skills=a.skills, matches=a.matches, gaps=a.gaps,
                    areas=a.areas, roadmap=plan, ats_report=a.ats)
    st.download_button("📥 Download full PDF guide", pdf, file_name="career_growth_guide.pdf", mime="application/pdf", type="primary")


def tab_ats(a):
    options = ["Top matches combined"] + [f"{m.job.title} · {m.job.company}" for m in a.matches[:20]]
    choice = st.selectbox("Check against", options)
    report = a.ats if choice == options[0] else ats.evaluate(a.resume, a.matches[options.index(choice) - 1].job.skills)
    left, right = st.columns([1, 2])
    gauge = go.Figure(go.Indicator(
        mode="gauge+number", value=report.score, title={"text": "ATS score"},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#1F3A5F"},
               "steps": [{"range": [0, 50], "color": "#f8d7da"}, {"range": [50, 75], "color": "#fff3cd"}, {"range": [75, 100], "color": "#d4edda"}]},
    ))
    gauge.update_layout(height=260, margin=dict(l=10, r=10, t=40, b=0))
    left.plotly_chart(gauge, use_container_width=True)
    right.dataframe(pd.DataFrame([{"Check": c.name, "Score": f"{c.score:g}/{c.max_score:g}", "Progress": c.score / c.max_score}
                                  for c in report.checks]),
                    column_config={"Progress": st.column_config.ProgressColumn(min_value=0, max_value=1, format="")},
                    hide_index=True, use_container_width=True)
    if report.keywords_found or report.keywords_missing:
        st.markdown("Keywords found: " + chips(report.keywords_found, "have"), unsafe_allow_html=True)
        st.markdown("Keywords missing: " + chips(report.keywords_missing, "miss"), unsafe_allow_html=True)
    st.subheader("How to fix it")
    for s in report.suggestions or ["Your resume is in good shape for ATS parsing."]:
        st.markdown(f"- {s}")


def tab_simulator(a):
    st.subheader("What if you learned…")
    candidates = [g.skill for g in a.gaps[:25]]
    added = st.multiselect("Pick skills to add to your profile", candidates, default=candidates[:2])
    if added:
        sim = simulate(a.matcher, a.resume.clean, a.skills, added, a.matches)
        c1, c2, c3 = st.columns(3)
        c1.metric("Avg match (top 10)", f"{round(sim.avg_after * 100)}%", f"{sim.gain:+} pts")
        c2.metric("Strong matches (60%+)", sim.strong_after, sim.strong_after - sim.strong_before)
        c3.metric("Skills added", len(added))
        df = pd.DataFrame([{"Job": f"{j.title[:35]} · {j.company[:20]}", "Before": round(b * 100), "After": round(af * 100)} for j, b, af in sim.changes])
        fig = px.bar(df.melt(id_vars="Job", var_name="When", value_name="Match %"), x="Match %", y="Job", color="When",
                     barmode="group", orientation="h", height=480, color_discrete_map={"Before": "#B0BEC5", "After": "#2E86AB"})
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), yaxis={"autorange": "reversed"})
        st.plotly_chart(fig, use_container_width=True)
    if st.button("Find my highest-impact next skill"):
        with st.spinner("Simulating each gap skill..."):
            best = best_next_skills(a.matcher, a.resume.clean, a.skills, a.gaps, a.matches)
        st.dataframe(pd.DataFrame(best, columns=["Skill", "Avg match gain (pts)", "New strong matches"]), hide_index=True, use_container_width=True)


def tab_market(a):
    jobs = [m.job for m in a.matches[:max(30, len(a.matches) // 2)]]
    st.subheader(f"Skill demand across your {len(jobs)} most relevant jobs")
    demand = pd.DataFrame(skill_demand(jobs), columns=["Skill", "Share"])
    demand["You have it"] = demand["Skill"].isin(a.skills).map({True: "Yes", False: "No"})
    demand["Share %"] = (demand["Share"] * 100).round()
    fig = px.bar(demand.sort_values("Share %"), x="Share %", y="Skill", color="You have it", orientation="h", height=520,
                 color_discrete_map={"Yes": "#27AE60", "No": "#C0392B"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig, use_container_width=True)
    rising = rising_skills(jobs)
    if rising:
        st.subheader("Rising skills (last 14 days vs earlier)")
        st.dataframe(pd.DataFrame(rising, columns=["Skill", "Change", "Recent share", "Earlier share"]), hide_index=True, use_container_width=True)
    st.subheader("Role families (K-Means over job embeddings)")
    scores = {id(c): fit(a.vector, a.skills, c) for c in a.clusters}
    clusters = sorted(a.clusters, key=lambda c: scores[id(c)], reverse=True)
    labels = [f"{c.label} ({c.size} jobs · fit {round(scores[id(c)] * 100)}%)" for c in clusters]
    pick = st.selectbox("Compare yourself with", labels)
    cluster = clusters[labels.index(pick)]
    categories, yours = radar(a.skills, cluster)
    if len(categories) >= 3:
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=[100] * len(categories) + [100], theta=categories + categories[:1], fill="toself", name="Role needs", opacity=0.25))
        fig.add_trace(go.Scatterpolar(r=yours + yours[:1], theta=categories + categories[:1], fill="toself", name="You"))
        fig.update_layout(polar={"radialaxis": {"range": [0, 100]}}, height=420, margin=dict(l=30, r=30, t=30, b=30))
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Top skills in this family:** " + chips([f"{s} {round(v * 100)}%" for s, v in cluster.top_skills], "nice"), unsafe_allow_html=True)
    st.subheader("Career paths closest to you")
    for p in career_paths(a.vector, a.skills, a.clusters):
        with st.container(border=True):
            st.markdown(f"**{p['role']}** · fit {round(p['similarity'] * 100)}% · {p['jobs']} jobs")
            st.markdown("Have: " + chips(p["have"], "have") + "<br>Learn: " + chips(p["learn"], "miss"), unsafe_allow_html=True)


def tab_assistant(a):
    st.caption("Runs Qwen2.5-0.5B-Instruct locally from Hugging Face. First use downloads the model (~1 GB); answers take a few seconds on CPU.")
    tool = st.radio("Tool", ["Interview questions", "Resume bullet improver", "Cover letter"], horizontal=True)
    job_labels = [f"{m.job.title} · {m.job.company}" for m in a.matches[:20]]
    if tool == "Interview questions":
        idx = job_labels.index(st.selectbox("Job", job_labels))
        if st.button("Generate questions", type="primary"):
            with st.spinner("Thinking like an interviewer..."):
                questions = generator.interview_questions(a.matches[idx].job)
            for kind, q, tip in questions:
                with st.expander(f"[{kind}] {q}"):
                    st.write(f"💡 {tip}")
    elif tool == "Resume bullet improver":
        found = bullets("\n".join(a.resume.sections.get(k, "") for k in ("experience", "projects")))
        weak = a.ats.weak_bullets or found
        default = weak[0] if weak else ""
        bullet = st.text_area("Bullet point", value=default, height=80)
        if st.button("Improve", type="primary") and bullet.strip():
            with st.spinner("Rewriting..."):
                options = generator.improve_bullet(bullet)
            for o in options:
                st.success(o)
            st.caption("Replace [metric] and [X%] with real numbers. Never add claims you can't back up.")
    else:
        idx = job_labels.index(st.selectbox("Job", job_labels))
        m = a.matches[idx]
        if st.button("Write cover letter", type="primary"):
            with st.spinner("Drafting..."):
                letter = generator.cover_letter(m.job, m.matched, [s for s in m.missing if s in m.job.core], a.resume.years_experience)
            st.text_area("Draft", letter, height=360)


def main():
    upload, portals, role, hours, deadline, clicked = sidebar()
    if clicked and upload:
        if not portals:
            st.error("Select at least one portal.")
            return
        with st.spinner("Reading resume, fetching live jobs and matching... (first run downloads the embedding model)"):
            warm_models()
            try:
                st.session_state.analysis = pipeline.run(upload.getvalue(), upload.name, portals, [role] if role else None)
            except (ValueError, RuntimeError) as error:
                st.error(str(error))
                return
    analysis = st.session_state.get("analysis")
    if not analysis:
        landing()
        return
    tabs = st.tabs(["🔎 Job Matches", "🧩 Skill Gaps", "📘 Learning Guide", "✅ ATS Checker", "🔮 What-If", "📈 Market Insights", "🤖 AI Assistant"])
    with tabs[0]:
        tab_matches(analysis)
    with tabs[1]:
        tab_gaps(analysis)
    with tabs[2]:
        tab_guide(analysis, hours, deadline)
    with tabs[3]:
        tab_ats(analysis)
    with tabs[4]:
        tab_simulator(analysis)
    with tabs[5]:
        tab_market(analysis)
    with tabs[6]:
        tab_assistant(analysis)


main()
