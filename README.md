# SkillBridge AI – Job Recommendation & Skill Gap Analysis

Upload a resume and get live job matches from Indian and global job portals, a ranked skill-gap report, an ATS score and a downloadable day-by-day PDF learning plan. Everything runs locally with Python libraries and open-source Hugging Face models; no paid or LLM APIs are used.

## Features

| Area | What it does |
| --- | --- |
| Resume parsing | PDF / DOCX / TXT, section detection, experience estimate, personal details removed before matching |
| Skill extraction | spaCy PhraseMatcher over a ~200-skill taxonomy with aliases (`ML` → Machine Learning) |
| Live job fetch | Internshala, Shine, Freshersworld, Cutshort (India) and Remotive, Arbeitnow, RemoteOK, Jobicy, Himalayas (global), cached for 6 h |
| Hybrid matching | `0.5 · embedding + 0.2 · TF-IDF + 0.3 · skill overlap`, embeddings from `all-MiniLM-L6-v2` indexed with FAISS |
| Skill gaps | Must-have vs nice-to-have per job, demand-weighted priority across your best matches |
| PDF guide | Prerequisite-ordered roadmap, topic-level daily plan, dates, milestones, free resources, project ideas, ATS fixes |
| ATS checker | Contact, sections, keyword match, action verbs, quantified impact, length, formatting |
| What-if simulator | Add skills and see how match scores and strong-match counts change; finds your highest-impact next skill |
| Market insights | Skill demand, rising skills, K-Means role families, radar chart vs a role, closest career paths |
| AI assistant | Interview questions, resume bullet rewrites and cover letters with `Qwen2.5-0.5B-Instruct` running locally |

Users choose from the supported portals only; adding custom portals is intentionally not supported.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```powershell
streamlit run app.py
```

The first analysis downloads `all-MiniLM-L6-v2` (~90 MB). The first AI-assistant request downloads `Qwen2.5-0.5B-Instruct` (~1 GB). Both run on CPU.

Try it with `samples/sample_resume.txt`.

## Tests

```powershell
python -m pytest tests -q
```

## Project layout

```
app.py                  Streamlit dashboard
jobmatch/
  parser.py             resume text extraction, sections, PII scrubbing
  skills.py             taxonomy loading, skill extraction and normalisation
  embeddings.py         sentence-transformer encoding
  portals/              one class per job portal
  fetcher.py            parallel, cached job fetching and enrichment
  matcher.py            hybrid TF-IDF + embedding + skill-overlap ranking
  gaps.py               gap analysis and improvement areas
  ats.py                ATS scoring
  roadmap.py            learning plan builder
  report.py             PDF guide (ReportLab)
  trends.py             clustering, demand, rising skills, radar, career paths
  simulator.py          what-if skill simulator
  generator.py          local LLM features
  pipeline.py           end-to-end analysis
  data/skills.json      skill taxonomy
  data/topics.json      per-skill syllabus
tests/                  pytest suite
```

## Limitations

- Job data depends on the portals' public pages and APIs; if a portal changes its layout, that source shows as unavailable and the rest keep working.
- Scanned or image-only resumes are not supported.
- Trends reflect the jobs fetched in the current search, not the whole market.
- The tool guides candidates; it does not make hiring decisions.
