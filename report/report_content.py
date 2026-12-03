import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY = json.loads((ROOT / "jobmatch" / "data" / "skills.json").read_text(encoding="utf8"))
TOPICS = json.loads((ROOT / "jobmatch" / "data" / "topics.json").read_text(encoding="utf8"))
EVAL = json.loads((ROOT / "samples" / "evaluation.json").read_text(encoding="utf8"))
CATEGORIES = Counter(s["category"] for s in TAXONOMY)
N_SKILLS, N_TOPICS = len(TAXONOMY), len(TOPICS)

TITLE = "AI-Based Job Recommendation and Skill Gap Analysis System"
PLACEHOLDERS = {
    "<<Title of the Project>>": TITLE,
    "<<Program Name>>": "Master of Technology (Computer Science)",
}
CHAPTER_NAMES = {
    "1": "INTRODUCTION", "2": "PROJECT PLANNING AND SCHEDULING", "3": "SYSTEM ANALYSIS", "4": "SYSTEM DESIGN",
    "5": "IMPLEMENTATION", "6": "SYSTEM TESTING", "7": "CONCLUSION OF THE PROJECT",
}
CH1_KEYS = {"1.1": "Background", "1.2": "Purpose of the Project", "1.3": "Project Scope", "1.4": "Project Objectives"}

COMPANY_CERTIFICATE = (
    "Not applicable. This project was carried out as an in-house academic project at the School of Computer Science & IT, "
    "Devi Ahilya Vishwavidyalaya, Indore, and not as a full-time project or internship with an external organisation."
)

ACKNOWLEDGEMENT = (
    "I would like to express my sincere gratitude to my project guide, <<Name of Faculty>>, School of Computer Science & IT, "
    "Devi Ahilya Vishwavidyalaya, Indore, for the continuous guidance, encouragement and valuable suggestions given throughout "
    "the course of this project. The regular reviews and constructive feedback helped shape both the system and this report."
    "\n\n"
    "I am thankful to the Head of the School and all faculty members of the School of Computer Science & IT for providing the "
    "academic environment, laboratory facilities and support needed to complete this work. I also thank the non-teaching staff "
    "of the School for their cooperation."
    "\n\n"
    "I acknowledge the open-source community whose work made this project possible, in particular the developers of Hugging Face "
    "Transformers and Sentence-Transformers, spaCy, scikit-learn, FAISS, Streamlit, ReportLab and PyMuPDF, and the public job "
    "boards whose listings were used for evaluation."
    "\n\n"
    "Finally, I am grateful to my family and friends for their constant support, patience and motivation during the project."
    "\n\n"
    "<<Student Name: Roll No.>>"
)

ABSTRACT = (
    "Job seekers, especially freshers, struggle to find which openings suit their profile and which skills they must learn "
    "for the roles they want. Job portals rank listings by keyword search, do not explain fit and leave skill planning to the "
    "candidate, while Applicant Tracking Systems (ATS) silently reject many resumes."
    "\n\n"
    "This project presents SkillBridge AI, a job recommendation and skill gap analysis system built only with open-source "
    "Python libraries and locally run Hugging Face models, without any paid AI API. The uploaded resume (PDF, DOCX or TXT) is "
    f"parsed and stripped of personal details; skills are extracted with a spaCy PhraseMatcher over a taxonomy of {N_SKILLS} "
    "skills, and the text is embedded with all-MiniLM-L6-v2. The top skills are used to fetch live jobs in parallel from a "
    "fixed set of nine sources: four Indian portals and five public job APIs. Jobs are ranked by a hybrid score of FAISS "
    "embedding similarity (50%), TF-IDF similarity (20%) and skill overlap (30%)."
    "\n\n"
    "Missing skills in the best-matching jobs are weighted by match score into prioritised gaps, which drive a "
    "prerequisite-aware learning roadmap scaled to the user's study hours and exported as a day-by-day PDF guide. Further "
    "features are an ATS checker, a what-if skill simulator, market insights using K-Means clustering with silhouette "
    "selection, and an assistant running Qwen2.5-0.5B-Instruct locally for interview questions, resume bullets and cover letters."
    "\n\n"
    "The system is a Streamlit web application with 20 automated tests. On three resumes evaluated against 231-340 live jobs "
    "each, the hybrid ranker achieved a mean Precision@10 and NDCG@10 of 1.00, against 0.93 and 0.94 for TF-IDF alone and 0.77 "
    "and 0.78 for skill overlap alone. A full analysis takes 25-50 seconds on a CPU-only laptop."
)

PORTALS = [
    ("Internshala", "India", "HTML scraping", "Fresher jobs, skills, salary, location"),
    ("Shine", "India", "HTML scraping", "Experience band, salary, skills"),
    ("Freshersworld", "India", "HTML scraping", "Entry-level jobs, qualification, location"),
    ("Cutshort", "India", "Embedded JSON (__NEXT_DATA__)", "Tech jobs, full skill list, remote type"),
    ("Remotive", "Global", "Public JSON API", "Remote jobs, tags, full description"),
    ("Arbeitnow", "Global", "Public JSON API (3 pages)", "Europe/remote jobs, tags"),
    ("RemoteOK", "Global", "Public JSON API", "Remote tech jobs, tags, salary"),
    ("Jobicy", "Global", "Public JSON API", "Remote jobs, industry, salary range"),
    ("Himalayas", "Global", "Public JSON search API", "Remote jobs, categories, salary"),
]

S = {}

S["Background"] = [
    ("P", "The Indian job market adds lakhs of graduates every year, and most of them begin their search on online job portals. "
          "These portals are designed around keyword search: a candidate types a role or a skill and scrolls through hundreds of "
          "listings, reading each one to decide whether it fits. The portal does not explain why a job is relevant, which "
          "requirements the candidate already meets, or what is missing. As a result, freshers often apply to unsuitable roles "
          "and miss roles they could have qualified for with a small amount of focused learning."),
    ("P", "At the same time, most medium and large employers screen resumes with Applicant Tracking Systems (ATS). An ATS parses "
          "the resume into structured fields and filters it on keywords, standard section headings and formatting. Resumes "
          "built with icons, tables, columns or vague bullet points are frequently rejected before a recruiter sees them, and "
          "the candidate never learns why."),
    ("P", "Recent progress in Natural Language Processing (NLP) offers a better approach. Transformer-based sentence embeddings "
          "such as Sentence-BERT map a resume and a job description into the same vector space, so that semantically similar "
          "texts are close even when they use different words. Small instruction-tuned language models can now run on an "
          "ordinary laptop CPU. Combined with classical techniques such as TF-IDF, rule-based entity matching and clustering, "
          "these models make it possible to build an explainable recommendation and career-guidance system without depending "
          "on paid cloud AI services."),
    ("P", "This project, SkillBridge AI, applies these techniques to connect three activities that are usually done separately: "
          "finding relevant jobs, understanding the skill gap for those jobs, and planning how to close that gap."),
]

S["Purpose of the Project"] = [
    ("P", "The purpose of the project is to give a job seeker a single tool that answers three practical questions after "
          "uploading a resume:"),
    ("B", ["**Which current openings fit me best, and why?** The system fetches live jobs from known portals and ranks them "
           "with an explainable score that shows meaning, keyword and skill components separately.",
           "**What am I missing for those jobs?** The system aggregates the missing skills of the best-matching jobs and "
           "prioritises them by how much demand they carry.",
           "**What should I study, in what order and for how many days?** The system produces a personalised learning "
           "roadmap and a downloadable PDF guide with daily tasks, topics, resources and projects."]),
    ("P", "A further purpose is to show that such a system can be built using only open-source Python libraries and Hugging Face "
          "models that run locally. No resume text is sent to any third-party AI service, which protects user privacy and keeps "
          "the running cost at zero."),
]

S["Project Scope"] = [
    ("P", "The scope of the project covers the following:"),
    ("B", ["Resume upload in PDF, DOCX or TXT format (up to 10 MB), text extraction, section detection and removal of "
           "personal details (email, phone, URLs, name line) before analysis.",
           f"Skill extraction against a curated taxonomy of {N_SKILLS} technical and soft skills in "
           f"{len(CATEGORIES)} categories, with aliases and case-sensitive handling of ambiguous terms.",
           "Live job fetching from a fixed list of nine sources (four Indian portals and five global public APIs), with "
           "parallel requests, a six-hour cache and de-duplication.",
           "Hybrid job ranking with sentence embeddings, FAISS, TF-IDF and skill overlap; filtering by portal, remote work and "
           "minimum match.",
           "Skill gap analysis with priorities, strengths and improvement areas.",
           "A learning roadmap with prerequisites, study-hour scaling, an optional deadline, and export as a PDF guide.",
           "An ATS checker, a what-if skill simulator, market insights (clusters, skill demand, career paths) and a local "
           "AI assistant (interview questions, bullet improvement, cover letter).",
           "A Streamlit web interface, automated tests and an offline evaluation script."]),
    ("P", "**Out of scope:** users cannot add their own job portals or URLs; the list of sources is fixed in the code. The "
          "system does not apply to jobs on the user's behalf, does not store user accounts or resumes on a server, and does "
          "not use any paid or proprietary AI API."),
]

S["Project Objectives"] = [
    ("B", ["To design a resume parser that extracts clean text, sections, links and an experience estimate from PDF, DOCX and "
           "TXT files while removing personally identifiable information.",
           "To build an accurate, explainable skill extractor using a curated taxonomy and spaCy PhraseMatcher.",
           "To integrate nine job sources behind a common interface and fetch relevant jobs in parallel using the resume's skills.",
           "To rank jobs with a hybrid of semantic embeddings (all-MiniLM-L6-v2 with FAISS), TF-IDF and skill overlap, and to "
           "show its benefit over single-signal baselines with Precision@k and NDCG.",
           "To identify and prioritise skill gaps from the best-matching jobs and turn them into a time-bound, "
           "prerequisite-ordered learning plan exported as a PDF guide.",
           "To provide an ATS compatibility score with actionable suggestions.",
           "To add engaging features: a what-if simulator, job-market clustering and an on-device language-model assistant.",
           "To achieve all of the above using only open-source Python libraries and Hugging Face models running locally."]),
]

S["2.1"] = [
    ("P", "The project was planned over a twelve-week academic semester and divided into ten phases. Each phase produced a "
          "working, testable deliverable so that the system could be built and tested in short iterations. Table 2.1 "
          "summarises the plan."),
    ("T", "Project plan", ["Phase", "Weeks", "Deliverable"], [
        ["Requirement analysis & literature review", "1-2", "Synopsis, requirements, choice of models and portals"],
        ["Data collection, skill taxonomy & syllabus", "2-3", f"skills.json ({N_SKILLS} skills), topics.json ({N_TOPICS} skills)"],
        ["Resume parsing & skill extraction", "3-4", "parser.py, skills.py with unit tests"],
        ["Job portal fetchers & caching", "4-5", "Nine portal classes, fetcher.py, JSON cache"],
        ["Embeddings, TF-IDF & hybrid matching", "5-7", "embeddings.py, matcher.py with FAISS"],
        ["Gap analysis, ATS checker & roadmap PDF", "7-8", "gaps.py, ats.py, roadmap.py, report.py"],
        ["Clustering, simulator & LLM assistant", "8-9", "trends.py, simulator.py, generator.py"],
        ["Streamlit dashboard", "8-10", "app.py with seven tabs"],
        ["Testing & evaluation", "10-11", "20 pytest tests, evaluate.py, evaluation.json"],
        ["Documentation & presentation", "12", "Project report, README, demo"],
    ], [4, 1.2, 5]),
]

S["2.2"] = [
    ("P", "The Work Breakdown Structure (WBS) decomposes the project into seven major work packages and their sub-tasks. "
          "Each leaf of the WBS maps to one module or artefact of the final system, which made it easy to track progress."),
    ("F", "figures/wbs.png", "Work Breakdown Structure of SkillBridge AI"),
]

S["2.3"] = [
    ("P", "The Gantt chart in Figure 2.2 shows the schedule of the ten phases across the twelve weeks. Some phases overlap: "
          "for example, the dashboard was developed in parallel with the analysis features so that each new feature could be "
          "seen in the user interface as soon as it was ready."),
    ("F", "figures/gantt.png", "Gantt chart of the project schedule"),
]

S["2.4"] = [
    ("P", "Figure 2.3 shows the PERT network of the main activities with their durations. Activities C (parser and skills) and "
          "D (portal fetchers) can run in parallel after the data and taxonomy work, and activities F (analysis features) and "
          "G (dashboard) can run in parallel after hybrid matching is ready."),
    ("F", "figures/pert.png", "PERT chart with the critical path"),
    ("P", "Using the Critical Path Method, the longest path is A → B → C → E → F → H → I with a total of ten weeks of work. "
          "Any delay in requirements, the taxonomy, the parser, the matching engine, the analysis features, testing or "
          "documentation delays the whole project. Activities D and G have one week of slack. The remaining two calendar weeks "
          "were kept as buffer for reviews and rework."),
]

S["2.5"] = [
    ("P", "The project was carried out individually under the supervision of the project guide. The responsibilities were "
          "distributed as shown in Table 2.2."),
    ("T", "Team structure and responsibilities", ["Member", "Role", "Responsibilities"], [
        ["<<Student Name: Roll No.>>", "Developer", "Requirement analysis, design, implementation of all modules, testing, evaluation and documentation"],
        ["<<Name of Faculty>>", "Project guide", "Review of synopsis and design, periodic progress reviews, feedback on the report"],
    ], [2.5, 1.5, 5]),
]

S["2.6"] = [
    ("P", "The project followed an **iterative and incremental** development methodology, close to the Agile approach. "
          "Instead of building the full system in one pass, a thin end-to-end version (upload → skills → jobs → matches) was "
          "built first, and each iteration then added one capability and its tests."),
    ("B", ["**Iteration 1:** resume parser, skill taxonomy and extractor.",
           "**Iteration 2:** portal fetchers, caching and a basic embedding ranker.",
           "**Iteration 3:** hybrid scoring, gap analysis, roadmap and PDF guide.",
           "**Iteration 4:** ATS checker, simulator, market insights and AI assistant.",
           "**Iteration 5:** evaluation, bug fixing and documentation."]),
    ("P", "Every iteration ended with a build-and-test loop: running the automated tests, then running the Streamlit app "
          "against live portals with sample resumes and checking the output by hand. Problems found this way, such as "
          "'TF-IDF' being detected as TensorFlow, salary text appearing in the experience field, or low-quality model output, "
          "were fixed in the next iteration and covered by new tests."),
]

S["2.7"] = [
    ("P", "The system is designed to run on an ordinary laptop without a GPU. The requirements are given in Tables 2.3 and 2.4."),
    ("T", "Hardware requirements", ["Component", "Minimum", "Used for development"], [
        ["Processor", "Dual-core x86-64, 2 GHz", "Intel Core i5 class (CPU only)"],
        ["RAM", "4 GB", "8 GB or more"],
        ["Storage", "3 GB free (libraries + models)", "SSD"],
        ["GPU", "Not required", "Not used"],
        ["Network", "Internet connection to fetch jobs", "Broadband"],
    ], [2, 3, 3]),
    ("T", "Software requirements", ["Software", "Version", "Purpose"], [
        ["Windows 10/11, Linux or macOS", "-", "Operating system"],
        ["Python", "3.10 or later (3.13 used)", "Programming language"],
        ["Streamlit, Plotly", ">= 1.40, >= 5.20", "Web interface and charts"],
        ["sentence-transformers, transformers, PyTorch", ">= 3.0, >= 4.44, >= 2.3", "Embeddings and local language model"],
        ["faiss-cpu", ">= 1.8", "Vector similarity search"],
        ["scikit-learn, NumPy, pandas", ">= 1.5, >= 1.26, >= 2.2", "TF-IDF, K-Means, silhouette, data handling"],
        ["spaCy", ">= 3.7", "PhraseMatcher skill extraction"],
        ["PyMuPDF, python-docx", ">= 1.24, >= 1.1", "Reading PDF and DOCX resumes"],
        ["requests, BeautifulSoup4", ">= 2.31, >= 4.12", "Calling job APIs and parsing portal pages"],
        ["ReportLab", ">= 4.2", "Generating the PDF learning guide"],
        ["pytest", ">= 8.0", "Automated testing"],
        ["Hugging Face models", "all-MiniLM-L6-v2, Qwen2.5-0.5B-Instruct", "Downloaded once, then run offline"],
        ["Web browser", "Chrome, Edge or Firefox", "Using the application"],
    ], [3.2, 2.6, 3]),
]

S["3.1"] = [
    ("P", "A job seeker who wants to move into a suitable role has to do several things by hand today: search many portals "
          "with different keywords, read each job description to judge fit, compare the listed requirements with their own "
          "skills, decide which skills to learn first, find learning material and plan a schedule, and make sure their resume "
          "will pass ATS screening. Each step uses different tools, and none of them uses the information produced by the "
          "others."),
]

S["3.1.1"] = [
    ("P", "Given a candidate's resume and a fixed set of job sources, the problem is to:"),
    ("B", ["retrieve current job openings relevant to the candidate's skills;",
           "rank them by suitability in a way the candidate can understand;",
           "determine which skills the candidate lacks for the best-suited roles and how important each one is;",
           "produce a realistic, ordered, time-bound learning plan for those skills; and",
           "assess how well the resume itself is likely to perform in automated screening,"]),
    ("P", "all while using only open-source, locally executed models and without exposing the candidate's personal data."),
]

S["3.1.2"] = [
    ("P", "The proposed solution, SkillBridge AI, is a single pipeline that starts from the uploaded resume and ends with "
          "ranked jobs, a gap report, a learning plan and a PDF guide. Its main ideas are:"),
    ("B", ["**Skills drive the search.** The top hard skills found in the resume become search keywords for the portals, "
           "optionally combined with a preferred role entered by the user.",
           "**Hybrid, explainable ranking.** Each job receives three component scores (semantic meaning, keywords and skill "
           "overlap) that are shown to the user along with matched and missing skills.",
           "**Demand-weighted gaps.** A missing skill is important if it is missing from many highly-matched jobs and is "
           "listed in the job's title or tags (must-have).",
           "**Actionable plan.** Gaps are ordered by prerequisites, sized by the user's study hours, split into learn and "
           "project stages, and exported as a PDF.",
           "**Local AI only.** Embeddings and text generation use small Hugging Face models run on the CPU; no external AI API "
           "is called."]),
]

S["3.2"] = [
    ("P", "Requirements were gathered from the project synopsis, from discussion with the guide and from a study of how "
          "existing portals and resume checkers work. They are divided into functional and non-functional requirements."),
]

S["3.2.1"] = [
    ("T", "Functional requirements", ["ID", "Requirement"], [
        ["FR1", "The user shall upload a resume in PDF, DOCX or TXT format of at most 10 MB."],
        ["FR2", "The system shall extract text and sections and remove email, phone, URLs and the name line before analysis."],
        ["FR3", "The system shall extract skills from the resume using the skill taxonomy."],
        ["FR4", "The user shall choose the job market (India + Global, India only, Global remote) and portals from the fixed list."],
        ["FR5", "The system shall fetch jobs from the selected portals using the resume's top skills and an optional preferred role."],
        ["FR6", "The system shall rank jobs by a hybrid match score and show matched skills and must-have gaps for each job."],
        ["FR7", "The user shall filter matches by portal, remote work and minimum match percentage, and open the original job page."],
        ["FR8", "The system shall list prioritised skill gaps, strengths and improvement areas."],
        ["FR9", "The system shall build a learning roadmap based on study hours per day and an optional deadline."],
        ["FR10", "The system shall generate a downloadable PDF guide with the plan, topics, resources and projects."],
        ["FR11", "The system shall compute an ATS score out of 100 with check-wise feedback and suggestions."],
        ["FR12", "The user shall simulate adding skills and see the change in match scores (what-if)."],
        ["FR13", "The system shall show market insights: job clusters, skill demand and suitable career paths."],
        ["FR14", "The system shall generate interview questions, improved resume bullets and a cover letter with a local model."],
        ["FR15", "Users shall not be able to add their own portals or URLs."],
    ], [1, 8]),
]

S["3.2.2"] = [
    ("T", "Non-functional requirements", ["Type", "Requirement"], [
        ["Privacy", "Personal details are removed before analysis; resume text is never sent to an AI API. Jobs are cached, resumes are not stored."],
        ["Cost", "Only free, open-source libraries and Hugging Face models; no paid API keys."],
        ["Performance", "A full analysis should finish within about one minute on a CPU-only laptop; ranking itself in well under one second."],
        ["Reliability", "If a portal fails or changes its layout, the other portals continue and the failure is reported in the status line."],
        ["Usability", "Single-page interface with tabs, plain-language labels and explanations for every score."],
        ["Portability", "Runs on Windows, Linux and macOS with Python 3.10 or later."],
        ["Maintainability", "Each portal is a small class with a common interface; modules are independent and covered by tests."],
        ["Politeness", "Requests use a timeout, a descriptive user agent, limited result counts and a six-hour cache to avoid load on portals."],
    ], [1.6, 7]),
]

S["3.3"] = [
    ("P", "The problem was analysed with data flow diagrams, which show how information moves between the user, the job "
          "portals, the processes and the data stores, and with use case and sequence diagrams, which show how the user "
          "interacts with the system."),
]

S["3.3.1"] = [
    ("P", "Figure 3.1 shows the context-level (level 0) DFD. The system exchanges data with two external entities: the job "
          "seeker, who supplies a resume and preferences and receives results, and the job portals, which receive search "
          "queries and return listings."),
    ("F", "figures/dfd0.png", "Data flow diagram, level 0 (context diagram)"),
    ("P", "Figure 3.2 decomposes the system into eight processes. The resume is parsed (1.0) and its skills are extracted "
          "using the skill taxonomy (2.0). The top skills drive job fetching (3.0), which reads and writes the job cache. "
          "Enriched jobs and resume skills are matched and ranked (4.0). The ranked matches feed gap analysis (5.0), the ATS "
          "check (7.0) and the trends and simulation process (8.0). Gaps are converted into a roadmap and PDF using the topic "
          "syllabus (6.0)."),
    ("F", "figures/dfd1.png", "Data flow diagram, level 1"),
]

S["3.3.2"] = [
    ("P", "The use case diagram in Figure 3.3 shows the functions available to the job seeker. Uploading a resume includes "
          "parsing and skill extraction; viewing matches includes fetching jobs; and the learning guide extends the gap view. "
          "The job portals and the local language model appear as secondary actors."),
    ("F", "figures/usecase.png", "Use case diagram"),
    ("P", "The sequence diagram in Figure 3.4 shows the order of messages when the user clicks 'Analyze my resume': the "
          "Streamlit app calls the pipeline, which parses the resume, extracts skills, fetches jobs from the portals (or the "
          "cache), builds the matcher, ranks jobs, analyses gaps, computes the ATS report and clusters the jobs before the "
          "results are displayed."),
    ("F", "figures/sequence.png", "Sequence diagram for resume analysis"),
]

S["3.4"] = [
    ("P", "SkillBridge AI does not use a relational database. The application is stateless per user session, and its "
          "persistent data consists of two read-only knowledge files and a file-based job cache, all stored as JSON. This "
          "keeps installation simple and avoids storing any personal data. The logical schema of each store is given below; "
          "the in-memory entities are described with the ER and class diagrams in Chapter 4."),
    ("T", "Data store D1: skill taxonomy (skills.json)", ["Field", "Type", "Description"], [
        ["name", "string", "Canonical skill name, e.g. 'scikit-learn' (primary key)"],
        ["aliases", "list of strings", "Alternative spellings matched in text, e.g. 'sklearn'"],
        ["category", "string", "One of " + ", ".join(sorted(CATEGORIES)[:6]) + " and others"],
        ["days", "integer", "Base number of days to learn the skill at 2 hours per day"],
        ["docs", "URL", "Official documentation or free learning resource"],
    ], [1.4, 1.6, 6]),
    ("T", "Data store D3: topic syllabus (topics.json)", ["Field", "Type", "Description"], [
        ["key", "string", "Skill name (foreign key to skills.json name)"],
        ["value", "list of strings", "Ordered list of 4-8 topics to study for the skill"],
    ], [1.4, 1.6, 6]),
    ("T", "Data store D2: job cache (.cache/jobs/<portal>_<keyword>.json)", ["Field", "Type", "Description"], [
        ["title, company, url, source", "string", "Basic job details; url + title + company form the de-duplication key"],
        ["location, salary, experience, posted", "string", "Details shown on the job card"],
        ["description", "string", "Plain text of the job description (HTML stripped)"],
        ["skills", "list of strings", "Normalised skills from tags, title and description"],
        ["core", "list of strings", "Must-have skills: skills in the title plus portal tags"],
        ["remote", "boolean", "Whether the job is remote or work from home"],
        ["saved_at", "timestamp", "Cache time; entries older than six hours are refetched"],
    ], [2.4, 1.4, 5]),
]

S["4.1"] = [
    ("P", "SkillBridge AI follows a layered architecture (Figure 4.1). The **presentation layer** is a Streamlit app with a "
          "sidebar for input and seven tabs for output. The **application layer** contains the pipeline that coordinates the "
          "work, and the feature modules: gap analysis, roadmap and PDF, ATS checker, simulator, trends and the AI assistant. "
          "The **AI and NLP layer** provides the parser, skill extractor, sentence embeddings, FAISS index, TF-IDF vectoriser, "
          "K-Means clustering and the local language model. The **data layer** contains the portal adapters, the JSON knowledge "
          "files and the job cache."),
    ("F", "figures/architecture.png", "System architecture"),
    ("P", "Each layer only calls the layer beneath it. For example, the app never calls a portal directly; it calls "
          "pipeline.run(), which calls the fetcher, which calls each portal adapter. This separation made it possible to test "
          "the analysis modules with fixed job data, without network access."),
]

S["4.2"] = [
    ("P", "The physical design describes how the system is organised into Python modules and runtime components. The code is "
          "a single Python package, jobmatch, plus the Streamlit entry point app.py. Models are downloaded from the Hugging "
          "Face Hub on first use and cached on disk, after which the system works offline except for fetching jobs. Job "
          "fetching uses a thread pool so that the nine portals are queried in parallel."),
    ("T", "Package structure", ["Module", "Responsibility"], [
        ["app.py", "Streamlit user interface: sidebar inputs, seven tabs, charts and downloads"],
        ["jobmatch/pipeline.py", "Runs the end-to-end analysis and returns an Analysis object"],
        ["jobmatch/parser.py", "Text extraction (PDF, DOCX, TXT), PII scrubbing, sections, experience estimate"],
        ["jobmatch/skills.py", "Taxonomy loading, PhraseMatcher extraction, normalisation of portal tags"],
        ["jobmatch/embeddings.py", "Sentence-transformer model, chunking and document vectors"],
        ["jobmatch/fetcher.py", "Search keywords, parallel fetching, caching, de-duplication, enrichment"],
        ["jobmatch/portals/", "Portal base class and nine adapters (india.py, global_boards.py)"],
        ["jobmatch/matcher.py", "FAISS index, TF-IDF, calibration and hybrid ranking"],
        ["jobmatch/gaps.py", "Skill gaps, priorities, strengths and improvement areas"],
        ["jobmatch/roadmap.py", "Prerequisite ordering, day scaling, tasks and milestones"],
        ["jobmatch/report.py", "PDF learning guide with ReportLab"],
        ["jobmatch/ats.py", "ATS rubric and suggestions"],
        ["jobmatch/simulator.py", "What-if simulation and best next skills"],
        ["jobmatch/trends.py", "Clustering, skill demand, rising skills, radar and career paths"],
        ["jobmatch/generator.py", "Local LLM: interview questions, bullet rewrite, cover letter"],
    ], [2.4, 6]),
]

S["4.2.1"] = [
    ("P", "The structure chart in Figure 4.2 shows the top-down decomposition of the system into modules and the main "
          "functions each module calls. The main controller (app.py) calls the pipeline, the roadmap and PDF builder, the "
          "simulator, the trend functions and the generator."),
    ("F", "figures/structure_chart.png", "Structure chart"),
]

S["4.2.2"] = [
    ("P", "Although no relational database is used, the main data entities and their relationships are shown in the ER "
          "diagram of Figure 4.3. A resume has many skills; a portal provides many jobs; each job requires many skills; a "
          "match links one resume with one job; skill gaps are derived from matches; and a roadmap consists of skill plans, "
          "each made of tasks."),
    ("F", "figures/er.png", "Entity relationship diagram"),
]

S["4.2.3"] = [
    ("P", "Figure 4.4 shows the class diagram. The system uses Python dataclasses for its entities (Job, Resume, Skill, "
          "Match, SkillGap, ATSReport, Cluster, Simulation, Roadmap, SkillPlan, Task and Analysis) and two behavioural classes: "
          "Portal, the abstract base class of the nine portal adapters, and Matcher, which owns the FAISS index and the TF-IDF "
          "model."),
    ("F", "figures/class_diagram.png", "Class diagram"),
    ("P", "**Object diagram (example).** For the sample data-analyst resume, one run produced the following objects: a Resume "
          "with 17 skills and an experience estimate of 0.5 years; 231 Job objects; a Matcher over these jobs; a top Match "
          "object for 'Data Analyst Intern' from Shine with score 0.89; SkillGap objects for Tableau (demand 0.21, High), "
          "Data Science, AWS, Statistics and Django; an ATSReport with score 86; and a Roadmap of about 120 days made of "
          "SkillPlan and Task objects."),
]

S["4.3"] = [
    ("P", "**Input design.** All input is collected in the sidebar so that the output area stays uncluttered. Inputs are "
          "validated: unsupported file types are refused by the uploader, resumes with fewer than 30 words are rejected with "
          "a clear message, and the hours slider and deadline field have fixed ranges."),
    ("T", "Input design", ["Input", "Control", "Validation / default"], [
        ["Resume file", "File uploader", "PDF, DOCX or TXT; max 10 MB; at least 30 words of text"],
        ["Job market", "Radio buttons", "India + Global (default), India only, Global remote"],
        ["Job portals", "Multi-select", "Only the fixed list for the chosen market; at least one"],
        ["Preferred role", "Text box", "Optional; added as the first search keyword"],
        ["Study hours per day", "Slider", "0.5 to 8 hours, default 2"],
        ["Finish plan within", "Number box", "Days, 0 = no limit"],
        ["What-if skills", "Multi-select", "Chosen from detected gaps"],
        ["Assistant inputs", "Select box / text area", "Target job; bullet text to improve"],
    ], [2, 2, 4.5]),
    ("P", "**Output design.** Results are organised into seven tabs so that each answers one question. Scores are always "
          "shown with their components, and every list has a short explanation."),
    ("T", "Output design", ["Tab / output", "Contents"], [
        ["Job Matches", "Job cards with match %, meaning/keyword/skill components, matched skills, must-have gaps and Apply link"],
        ["Skill Gaps", "Metrics, detected skills, demand chart, gap table, strengths and improvement areas"],
        ["Learning Guide", "Gantt-style timeline, per-skill plans and the PDF guide download"],
        ["ATS Checker", "Score gauge, check-wise scores, suggestions, keywords found/missing, weak bullets"],
        ["What-If", "Simulated change in average match and strong matches; best next skills"],
        ["Market Insights", "Job clusters, skill radar, skill demand, rising skills and career paths"],
        ["AI Assistant", "Interview questions, improved bullets and a cover letter generated locally"],
        ["PDF guide", "Profile summary, gaps, day-by-day plan, topics, resources, projects and milestones"],
    ], [2, 6.5]),
]

S["4.4"] = [
    ("P", "This section presents the main algorithms of the system in pseudo-code."),
    ("A", "Resume parsing and PII scrubbing", """
Input : file bytes B, file name N
Output: Resume R
1. if N ends with .pdf  then T <- text of every page (PyMuPDF)
   else if N ends with .docx then T <- paragraphs and table cells (python-docx)
   else T <- B decoded as UTF-8
2. has_email <- EMAIL matches T ; has_phone <- PHONE matches T ; links <- URLs in T
3. C <- T with emails, URLs and phone numbers removed
4. remove the first line of C if it has at most 4 words and is not a section heading (name line)
5. if word_count(T) < 30 then raise "not enough text"
6. sections <- split T at known headings (experience, education, skills, projects, ...)
7. years <- largest explicit "N years" in the experience section,
            else the sum of its year ranges (open ranges end this year)
8. return R(raw=T, clean=C, sections, has_email, has_phone, links, years)"""),
    ("A", "Skill extraction with PhraseMatcher", """
Input : text T, taxonomy S
Output: ordered list of skill names
1. build matcher M_lower on token LOWER for every name/alias in S
2. build matcher M_case on token ORTH for ambiguous terms (e.g. "Go", "R", "C")
3. doc <- blank English tokenizer(T)
4. for each match m in M_lower(doc) + M_case(doc):
       counts[canonical(m)] += 1
5. return skills sorted by count descending (ties keep first-seen order)"""),
    ("A", "Hybrid job ranking", """
Input : resume text R, resume skills K, jobs J, weights w = (0.5, 0.2, 0.3)
Output: matches sorted by score
1. V_J <- normalised embeddings of every job text ; index <- FAISS IndexFlatIP(V_J)
2. TF  <- TF-IDF(1-2 grams) fitted on job texts
3. v_R <- mean of normalised chunk embeddings of R (180 words, overlap 30)
4. dense  <- index.search(v_R) ; sparse <- TF(J) . TF(R) ; sparse <- sparse / max(sparse)
5. for each job j:
       e <- clip((dense[j] - 0.15) / 0.5, 0, 1)
       H <- hard (non-soft) skills of j
       if H is empty: s <- (w_e*e + w_t*sparse[j]) / (w_e + w_t)
       else          : o <- |H ∩ K| / |H| ; s <- w_e*e + w_t*sparse[j] + w_s*o
       record matched = H ∩ K and missing = H - K
6. return jobs sorted by s descending"""),
    ("A", "Demand-weighted skill gap analysis", """
Input : ranked matches M, k = 20
Output: list of SkillGap
1. P <- first k matches ; W <- sum of scores in P
2. for each match m in P, for each missing skill s of m:
       weight[s] += m.score ; count[s] += 1
       if s in m.job.core then must_votes[s] += 1
3. for each skill s:
       demand <- weight[s] / W
       must_have <- 2 * must_votes[s] >= count[s]
       priority <- Critical if must_have and demand >= 0.25
                   High     if must_have or demand >= 0.20
                   Medium   otherwise
4. return gaps sorted by (must_have, demand) descending"""),
    ("A", "Learning roadmap generation", """
Input : gaps G, resume skills K, hours h, max skills n = 6, deadline D (optional)
Output: Roadmap
1. C <- first n hard-skill gaps of G, reordered so prerequisites come first (DFS)
2. for each gap g in C:
       known <- number of resume skills in g's category
       days  <- max(3, ceil(g.base_days * (2 / h) * discount(known)))
3. if D given and total days + revisions + 3 > D: scale every days value down proportionally
4. day <- 1
   for each skill plan p:
       topics <- syllabus(p.skill) ; learn <- 70% of days ; project <- 30% of days
       add Learn tasks covering topic bundles, then a Mini project task
       add milestone "p complete" ; after every 2nd skill add a 1-day Revision task
5. add a 3-day Job readiness capstone ; total_days <- last day
6. return Roadmap(tasks, milestones, total_days)"""),
    ("A", "ATS compatibility scoring", """
Input : Resume R, target keywords T (core skills of the top 5 jobs)
Output: ATSReport
1. contact     (10) <- 4*email + 3*phone + 3*(LinkedIn or GitHub link)
2. sections    (20) <- 6 experience + 4 education + 6 skills + 4 projects if present
3. keywords    (25) <- 25 * |skills(R) ∩ T| / |T|
4. bullets B <- bullet lines of experience and projects
   verbs  (10) <- 10 * min(share of B starting with a strong verb / 0.6, 1)
   impact (10) <- 10 * min(share of B containing a number / 0.4, 1)
5. length      (10) <- 10 if 300 <= words <= 700 (900 for 5+ years) else 5 or 6
6. readability (15) <- 15 minus penalties for pronouns, cliches, symbols, long lines, tables
7. score <- round(100 * sum(scores) / 100)
8. suggestions <- notes of the weakest checks first"""),
    ("A", "Job market clustering with silhouette selection", """
Input : job embeddings V (n x 384), max_k = 8
Output: clusters
1. if n < 8 then return one cluster
2. best <- none
   for k in 2 .. min(max_k, n / 4):
       labels <- KMeans(k, n_init=10, random_state=42).fit(V)
       s <- silhouette_score(V, labels)
       if s > best.s then best <- (k, labels, s)
3. for each cluster c of best:
       label <- most common cleaned job title words in c
       top_skills <- most frequent skills of jobs in c ; centroid <- mean of V in c
4. fit(c) <- 0.5 * clip((cos(resume, centroid) - 0.2) / 0.6, 0, 1)
            + 0.5 * share-weighted coverage of c's hard top_skills by the resume
5. the dashboard shows clusters sorted by fit, so the best-suited market segment comes first"""),
    ("A", "What-if skill simulation", """
Input : matcher, resume text R, skills K, added skills A, baseline matches M
Output: Simulation
1. R' <- R + "Skills: " + A ; K' <- K ∪ A
2. M' <- matcher.rank(R', K')
3. avg_before <- mean score of top 10 in M ; avg_after <- mean score of top 10 in M'
4. strong_before <- |{m in M : score >= 0.6}| ; strong_after likewise for M'
5. gain <- 100 * (avg_after - avg_before)
6. best next skills: run steps 1-5 with each of the top 8 gaps alone and sort by gain"""),
]

S["5.1"] = [
    ("P", "The system is implemented in Python as the package jobmatch (about 1,500 lines) and the Streamlit app app.py. "
          "Following the requirement for clean code, the source uses descriptive names, small functions and dataclasses "
          "instead of long comments. The key parts of the source code are reproduced below; the complete code is available in "
          "the project repository (see Appendix A)."),
    ("C", "Listing 5.1: Portal base class and job record (jobmatch/portals/base.py)", ("jobmatch/portals/base.py", "Portal")),
    ("C", "Listing 5.2: Skill extraction (jobmatch/skills.py)", ("jobmatch/skills.py", "extract_skills")),
    ("C", "Listing 5.3: Document embedding (jobmatch/embeddings.py)", ("jobmatch/embeddings.py", "document_vector")),
    ("C", "Listing 5.4: Hybrid ranking (jobmatch/matcher.py)", ("jobmatch/matcher.py", "Matcher.rank")),
    ("C", "Listing 5.5: Gap analysis (jobmatch/gaps.py)", ("jobmatch/gaps.py", "analyze")),
    ("C", "Listing 5.6: Roadmap builder (jobmatch/roadmap.py)", ("jobmatch/roadmap.py", "build")),
    ("C", "Listing 5.7: Market clustering (jobmatch/trends.py)", ("jobmatch/trends.py", "cluster_jobs")),
    ("C", "Listing 5.8: Local language model call (jobmatch/generator.py)", ("jobmatch/generator.py", "chat")),
    ("C", "Listing 5.9: End-to-end pipeline (jobmatch/pipeline.py)", ("jobmatch/pipeline.py", "run")),
]

S["5.2"] = [
    ("P", "The modules are integrated through the pipeline module and the Streamlit app. pipeline.run() takes the uploaded "
          "bytes and the selected portals and returns a single Analysis object holding the resume, skills, matches, gaps, "
          "ATS report, matcher, resume vector and clusters. The app keeps this object in Streamlit session state, so that "
          "switching tabs, moving the hours slider or running a what-if simulation reuses it without fetching jobs again. "
          "Expensive resources (the embedding model, the language model and the spaCy matcher) are loaded once and cached "
          "with functools.lru_cache."),
    ("T", "Integration of modules", ["Module", "Uses", "Used by"], [
        ["parser", "PyMuPDF, python-docx", "pipeline"],
        ["skills", "spaCy, skills.json", "parser output, fetcher, ats, pipeline"],
        ["embeddings", "sentence-transformers", "matcher, pipeline, trends"],
        ["portals/*", "requests, BeautifulSoup", "fetcher"],
        ["fetcher", "portals, skills, cache", "pipeline"],
        ["matcher", "embeddings, FAISS, scikit-learn TF-IDF", "pipeline, simulator"],
        ["gaps", "skills", "pipeline, roadmap"],
        ["ats", "skills", "pipeline, app"],
        ["roadmap", "skills, topics.json", "report, app"],
        ["report", "ReportLab, roadmap", "app (PDF download)"],
        ["trends", "scikit-learn K-Means, silhouette", "pipeline, app"],
        ["simulator", "matcher", "app"],
        ["generator", "transformers (Qwen2.5-0.5B-Instruct)", "app"],
    ], [2, 3.6, 3]),
    ("P", "Integration was verified at three levels: automated tests that run the pipeline on fixture jobs, the evaluation "
          "script that runs the full pipeline against live portals for three resumes, and manual end-to-end runs of the app "
          "in a browser."),
]

S["5.3"] = [
    ("P", "This section shows the running application for the sample data-analyst resume with the market set to 'India "
          "only' and the preferred role 'Data Analyst'."),
    ("F", "screens/01_landing.png", "Sidebar inputs and landing screen"),
    ("F", "screens/02_matches.png", "Job Matches tab with explainable match scores"),
    ("F", "screens/03_skill_gaps.png", "Skill Gaps tab with demand-weighted gaps"),
    ("F", "screens/04_learning_guide.png", "Learning Guide tab with the study timeline"),
    ("F", "screens/05_ats_checker.png", "ATS Checker tab"),
    ("F", "screens/06_whatif.png", "What-If simulator tab"),
    ("F", "screens/07_market_insights.png", "Market Insights tab"),
    ("F", "screens/08_ai_assistant.png", "AI Assistant tab running the local language model"),
    ("F", "screens/09_pdf_guide_p1.png", "First page of the generated PDF learning guide", 4.2),
    ("F", "screens/09_pdf_guide_p3.png", "Day-by-day plan page of the PDF learning guide", 4.2),
    ("P", "**Dataset details.** The system does not use a fixed training dataset; it works on live job listings fetched at run "
          "time. The knowledge data created for the project is listed in Table 5.2."),
    ("T", "Dataset details", ["Data", "Size", "Source / use"], [
        ["Skill taxonomy (skills.json)", f"{N_SKILLS} skills, {len(CATEGORIES)} categories", "Curated by hand; skill extraction, categories, base learning days, docs links"],
        ["Topic syllabus (topics.json)", f"{N_TOPICS} skills, 4-8 topics each", "Curated from official documentation; roadmap and PDF topics"],
        ["Job portals", "9 sources", "Fetched live; cached six hours"],
        ["Sample resumes", "3 (data, web, Java)", "Written for testing and evaluation (samples/)"],
        ["Evaluation run", f"{sum(c['jobs'] for c in EVAL['cases'].values())} jobs", "Live jobs fetched for the three sample resumes (samples/evaluation.json)"],
        ["all-MiniLM-L6-v2", "22.7 M parameters, 384-d", "Pretrained sentence embedding model (Hugging Face)"],
        ["Qwen2.5-0.5B-Instruct", "0.5 B parameters", "Pretrained instruction-tuned language model (Hugging Face)"],
    ], [2.6, 2.2, 4.5]),
    ("T", "Job sources", ["Portal", "Region", "Access method", "Data used"],
        [list(p) for p in PORTALS], [1.6, 1, 2.4, 3.4]),
]

S["6.1"] = [
    ("P", "Test cases were designed with both black-box and white-box techniques. Black-box cases use equivalence classes "
          "(valid PDF, DOCX and TXT resumes; empty or unsupported files) and boundary values (resume shorter than 30 words, "
          "deadline shorter than the plan). White-box cases target specific branches, such as jobs without hard skills in the "
          "ranker, case-sensitive skill terms, and rejection of model rewrites that invent facts. Automated tests are written "
          "with pytest and use fixtures: a sample resume and a fixed set of jobs, so they run without the network."),
]

S["6.1.1"] = [
    ("T", "Unit test cases", ["ID", "Test (module)", "Input", "Expected result", "Status"], [
        ["UT1", "test_extracts_common_skills (skills)", "Text with Flask, k8s, ML, REST APIs", "Canonical names incl. Kubernetes, Machine Learning", "Pass"],
        ["UT2", "test_ambiguous_words_need_proper_case (skills)", "'go to the office' vs 'Languages: Go'; 'TF-IDF'", "Only proper-case Go matched; no TensorFlow", "Pass"],
        ["UT3", "test_normalize_portal_tags (skills)", "'Amazon Web Services (AWS)', 'reactjs'", "AWS, React; unknown tag gives None", "Pass"],
        ["UT4", "test_parse_resume_sections_and_pii (parser)", "Sample resume", "Sections found; email/phone removed", "Pass"],
        ["UT5-6", "test_parse_docx_and_pdf (parser)", "Same resume as DOCX and PDF", "Same skills as TXT", "Pass"],
        ["UT7", "test_rejects_empty_or_unsupported (parser)", "Empty file, .png", "ValueError raised", "Pass"],
        ["UT8", "test_ats_flags_weak_bullets (ats)", "'Responsible for...' bullets", "Weak bullets listed", "Pass"],
        ["UT9", "test_age_parsing (trends)", "'1 week ago', '3 days ago', 'Today'", "7, 3 and 0 days", "Pass"],
        ["UT10", "test_role_label_strips_noise (trends)", "'Senior Data Analyst', 'Jr. Data Analyst'", "'Data Analyst'", "Pass"],
        ["UT11", "test_question_extraction_from_messy_model_output (generator)", "Numbered, quoted LLM text", "Two clean questions", "Pass"],
        ["UT12", "test_rewrites_that_invent_facts_are_rejected (generator)", "Rewrite about unrelated audits", "Rewrite rejected", "Pass"],
        ["UT13", "test_rule_rewrite_and_templates (generator)", "'Worked on a Flask dashboard...'", "'Built a Flask dashboard...'", "Pass"],
    ], [0.8, 3.2, 2.2, 2.4, 0.8]),
]

S["6.1.2"] = [
    ("T", "Integration test cases", ["ID", "Test", "Modules integrated", "Expected result", "Status"], [
        ["IT1", "test_ranking_prefers_relevant_jobs", "parser, skills, embeddings, matcher", "Data jobs ranked above unrelated jobs", "Pass"],
        ["IT2", "test_gap_analysis", "matcher, gaps", "Expected missing skills reported with priorities", "Pass"],
        ["IT3", "test_roadmap_orders_prerequisites_and_is_contiguous", "gaps, roadmap", "Prerequisites first; no gaps between days", "Pass"],
        ["IT4", "test_deadline_compresses_plan", "gaps, roadmap", "Plan fits within the deadline", "Pass"],
        ["IT5", "test_pdf_builds", "roadmap, report", "Valid multi-page PDF produced", "Pass"],
        ["IT6", "test_simulation_adding_missing_skill_helps", "matcher, simulator", "Adding a gap skill raises scores", "Pass"],
        ["IT7", "test_clusters_radar_and_paths", "embeddings, trends", "Clusters, radar and paths produced", "Pass"],
    ], [0.8, 3, 2.6, 2.6, 0.8]),
]

S["6.1.3"] = [
    ("P", "System testing exercised the complete application through the browser with live portals. Each case was run with "
          "the three sample resumes."),
    ("T", "System test cases", ["ID", "Scenario", "Expected result", "Observed"], [
        ["ST1", "Upload data resume, India + Global, all portals", "Jobs from all portals ranked; all tabs filled", "231 jobs, top match 89%"],
        ["ST2", "India only, preferred role 'Data Analyst'", "Only Indian portals queried; role used as keyword", "207 jobs, role first in search list"],
        ["ST3", "Global remote only", "Only the five global APIs used", "As expected"],
        ["ST4", "Change study hours from 2 to 4", "Plan length roughly halves, no refetch", "As expected"],
        ["ST5", "Set deadline of 60 days", "Plan compressed to <= 60 days", "As expected"],
        ["ST6", "Download PDF guide", "Multi-page PDF opens with plan and resources", "6-page PDF"],
        ["ST7", "What-if: add Tableau", "Average match and strong matches increase", "As expected"],
        ["ST8", "AI Assistant: questions, bullet, cover letter", "Text generated locally within ~1 minute", "As expected"],
        ["ST9", "One portal unavailable", "Others continue; status shows 'unavailable'", "As expected"],
        ["ST10", "Upload image or 10-word file", "Clear error message, no crash", "As expected"],
    ], [0.8, 3, 3, 2.2]),
]

S["6.1.4"] = [
    ("P", "Acceptance testing checked the system against the objectives stated in the synopsis and Chapter 1."),
    ("T", "Acceptance test results", ["Acceptance criterion", "Result"], [
        ["Resume upload and embedding creation using a Hugging Face model", "Accepted"],
        ["Jobs fetched only from the fixed list of portals related to resume skills", "Accepted"],
        ["Users cannot add their own portals", "Accepted (no such input exists)"],
        ["Skill gaps and improvement areas shown", "Accepted"],
        ["Full PDF guide with what to study and in how many days", "Accepted"],
        ["ATS resume checker", "Accepted"],
        ["Additional features (what-if, market insights, AI assistant)", "Accepted"],
        ["No Claude or other paid AI API used", "Accepted (only local models)"],
    ], [6, 3]),
]

S["6.2"] = [
    ("P", "Beyond functional testing, the following specific tests were carried out."),
    ("B", ["**Ranking quality test.** The evaluation script (scripts/evaluate.py) runs the pipeline for three resumes against "
           "live jobs and compares four scoring variants using Precision@5, Precision@10 and NDCG@10. Relevance labels are "
           "assigned automatically from job titles with role-specific patterns (for example data|analyst|machine learning "
           "for the data resume), so they are a proxy for human judgement.",
           "**Performance test.** Time for the full pipeline, for building the index and for ranking was measured for each "
           "resume.",
           "**Robustness test.** Portals were tested with keywords that return no results (for example 'rest-api'), which "
           "exposed a crash in the Cutshort adapter that was then fixed. A weight setting with zero text weight exposed a "
           "division by zero in the ranker, also fixed.",
           "**Security and privacy test.** It was verified that emails, phone numbers and URLs are removed from the text "
           "passed to the models, that only fixed portal URLs are contacted, and that no data is sent to any AI service.",
           "**Model output test.** Generated interview questions and bullet rewrites were checked for formatting problems and "
           "invented facts; filters were added for both."]),
    ("T", "Portal availability in the evaluation run (jobs returned)", ["Portal"] + list(EVAL["cases"]),
        [[p] + [str(EVAL["cases"][c]["status"][p]).replace("unavailable (TypeError)", "error*") for c in EVAL["cases"]]
         for p in EVAL["cases"]["Data analyst / ML"]["status"]], [2, 2, 2, 2]),
    ("P", "* The Cutshort error occurred before the fix described above; after the fix the adapter returns an empty list for "
          "keywords that have no Cutshort page."),
]

S["6.3"] = [
    ("P", "All 20 automated tests pass. The results are summarised in Table 6.6."),
    ("T", "Test summary report", ["Test level", "Cases", "Passed", "Failed"], [
        ["Unit tests (automated)", "13", "13", "0"],
        ["Integration tests (automated)", "7", "7", "0"],
        ["System tests (manual)", "10", "10", "0"],
        ["Acceptance tests", "8", "8", "0"],
        ["Total", "38", "38", "0"],
    ], [3, 1.5, 1.5, 1.5]),
    ("P", "Defects found and fixed during testing included: 'TF-IDF' detected as TensorFlow because of a 'tf' alias; salary "
          "text stored as experience for Internshala jobs; salary values returned as strings by Jobicy; poor answers from the "
          "first language model (flan-t5-base), which was replaced by Qwen2.5-0.5B-Instruct; generated questions with quotes "
          "and numbering; bullet rewrites that invented numbers; market clusters dominated by unrelated jobs; a Cutshort crash "
          "on keywords without results; and a division by zero in the ranker for zero text weight."),
]

mean = EVAL["mean"]
S["7.1"] = [
    ("P", "The system meets all the functional requirements. For the sample data-analyst resume it fetched 231 live jobs from "
          "nine sources, ranked 'Data Analyst Intern' (89%), 'Machine Learning Engineering' (87%) and 'Data Analytics "
          "Associate' (86%) at the top, identified Tableau, Data Science, AWS, Statistics and Django as the main gaps, gave an "
          "ATS score of 86 and produced a learning plan of about four months at two hours per day."),
    ("P", "Ranking quality was measured on three resumes. Table 7.1 and Figure 7.1 compare the hybrid score with each of its "
          "signals used alone."),
    ("T", "Ranking quality (mean of three resumes)", ["Scoring variant", "Precision@5", "Precision@10", "NDCG@10"],
        [[name, f"{v['p5']:.2f}", f"{v['p10']:.2f}", f"{v['ndcg10']:.2f}"] for name, v in mean.items()], [3.4, 1.6, 1.6, 1.6]),
    ("F", "figures/evaluation.png", "Ranking quality of the scoring variants"),
    ("P", "The hybrid score ranked only relevant jobs in the top ten for all three resumes. Embeddings alone were close, "
          "keyword similarity alone failed on the web-developer resume (P@10 = 0.80), and skill overlap alone was the "
          "weakest (P@10 = 0.77), because short job posts with few tags can reach 100% overlap. Combining the signals removes "
          "the weaknesses of each. Because the relevance labels come from job-title patterns, these figures are an "
          "approximation of real relevance."),
    ("T", "Run statistics per resume", ["Resume", "Jobs", "Relevant", "Pipeline (s)", "Clusters", "Silhouette", "ATS"],
        [[c, v["jobs"], v["relevant"], v["pipeline_s"], v["clusters"], v["silhouette"], v["ats"]] for c, v in EVAL["cases"].items()],
        [2.4, 1, 1.2, 1.4, 1.2, 1.4, 0.8]),
    ("P", "Ranking itself takes 10-20 milliseconds once the index is built. Most of the pipeline time is spent fetching jobs "
          "and encoding them (14-22 seconds for 230-340 jobs on a CPU). The silhouette scores (0.08-0.09) are low, as is "
          "usual for short texts in a 384-dimensional embedding space, but the clusters produced readable groups such as data "
          "analyst, machine learning engineer and business analyst roles."),
]

S["7.2"] = [
    ("P", "SkillBridge AI shows that an effective job recommendation and career-guidance system can be built with only "
          "open-source Python libraries and small Hugging Face models running on a laptop CPU. By combining semantic "
          "embeddings, keyword similarity and explicit skill overlap, it ranks live jobs better than any single signal and "
          "explains each score. Its demand-weighted gap analysis, prerequisite-aware roadmap and PDF guide turn the ranking "
          "into a concrete study plan, and the ATS checker, what-if simulator, market insights and local AI assistant help the "
          "user improve both skills and resume. All personal data stays on the user's machine, and the system costs nothing "
          "to run."),
]

S["7.3"] = [
    ("B", ["Portal scrapers depend on the current HTML structure of each site; layout changes can break an adapter until it "
           "is updated. Some large portals do not permit automated access and were deliberately not used.",
           f"Skill extraction is limited to the {N_SKILLS} skills in the taxonomy; unseen skills are not detected, and short "
           "phrases can occasionally be ambiguous (for example 'Sales' in 'Sales Analysis').",
           "Relevance in the evaluation was judged by job-title patterns rather than by human experts, and only three resumes "
           "were tested.",
           "The 0.5-billion-parameter language model is fast enough for a CPU but less fluent than large models, and its "
           "output still needs to be reviewed by the user.",
           "Learning durations are estimates based on base days per skill, study hours and related known skills; actual pace "
           "varies by person.",
           "Analysis needs an internet connection for job fetching and takes 25-50 seconds on first run."]),
]

S["7.4"] = [
    ("B", ["Fine-tune the embedding model on resume-job pairs labelled by recruiters, and evaluate with human relevance labels.",
           "Learn the hybrid weights automatically from user feedback (clicks and applications) instead of fixing them.",
           "Grow the taxonomy automatically by mining frequent new terms from job descriptions.",
           "Add progress tracking so that a user can mark roadmap tasks as done and see their match scores improve over time.",
           "Support more Indian languages for resumes and add more official job sources such as government portals.",
           "Package the system as a desktop or mobile app and use a quantised larger language model for better generation."]),
]

S["7.5"] = [
    ("B", ["Combining simple, well-understood methods (TF-IDF, rule-based matching) with modern embeddings gives better and "
           "more explainable results than relying on one technique.",
           "Real-world data is messy: each portal formats salary, experience and dates differently, so robust parsing and "
           "defensive code are essential.",
           "Small local language models need careful prompting, output parsing and fact-checking filters to be useful.",
           "Building and testing in short iterations, with automated tests for every bug found, kept the system stable while "
           "features were added.",
           "Evaluation must be planned early; measuring ranking quality changed design decisions such as the score "
           "calibration and the must-have skill rule."]),
]

S["REFERENCES"] = [
    ("N", [
        "N. Reimers and I. Gurevych, \"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\" in Proc. EMNLP-IJCNLP, 2019, pp. 3982-3992.",
        "W. Wang, F. Wei, L. Dong, H. Bao, N. Yang and M. Zhou, \"MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers,\" in Proc. NeurIPS, 2020.",
        "J. Johnson, M. Douze and H. Jégou, \"Billion-scale similarity search with GPUs,\" IEEE Transactions on Big Data, vol. 7, no. 3, pp. 535-547, 2021.",
        "Qwen Team, \"Qwen2.5 Technical Report,\" arXiv:2412.15115, 2024.",
        "A. Vaswani et al., \"Attention Is All You Need,\" in Proc. NeurIPS, 2017, pp. 5998-6008.",
        "G. Salton and C. Buckley, \"Term-weighting approaches in automatic text retrieval,\" Information Processing & Management, vol. 24, no. 5, pp. 513-523, 1988.",
        "P. J. Rousseeuw, \"Silhouettes: a graphical aid to the interpretation and validation of cluster analysis,\" Journal of Computational and Applied Mathematics, vol. 20, pp. 53-65, 1987.",
        "K. Järvelin and J. Kekäläinen, \"Cumulated gain-based evaluation of IR techniques,\" ACM Transactions on Information Systems, vol. 20, no. 4, pp. 422-446, 2002.",
        "F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.",
        "T. Wolf et al., \"Transformers: State-of-the-Art Natural Language Processing,\" in Proc. EMNLP: System Demonstrations, 2020, pp. 38-45.",
        "M. Honnibal, I. Montani, S. Van Landeghem and A. Boyd, \"spaCy: Industrial-strength Natural Language Processing in Python,\" 2020. [Online]. Available: https://spacy.io",
        "C. Lops, M. de Gemmis and G. Semeraro, \"Content-based recommender systems: State of the art and trends,\" in Recommender Systems Handbook, Springer, 2011, pp. 73-105.",
        "Streamlit Inc., \"Streamlit documentation.\" [Online]. Available: https://docs.streamlit.io",
        "Hugging Face, \"sentence-transformers/all-MiniLM-L6-v2 model card.\" [Online]. Available: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2",
        "Hugging Face, \"Qwen/Qwen2.5-0.5B-Instruct model card.\" [Online]. Available: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct",
        "ReportLab, \"ReportLab PDF Library User Guide.\" [Online]. Available: https://docs.reportlab.com",
    ]),
]

S["APPENDICES"] = [
    ("S", "Appendix A: Source code repository"),
    ("P", "The complete source code, tests, sample resumes and evaluation results are available at "
          "https://github.com/akshat0222/SkillBridge-AI-Job-Recommendation-Skill-Gap-Analysis."),
    ("S", "Appendix B: Installation and running"),
    ("C", "Commands", "python -m pip install -r requirements.txt\npython -m streamlit run app.py\n\n"
                      "python -m pytest -q\npython scripts/evaluate.py"),
    ("P", "The two Hugging Face models are downloaded automatically on first use (about 1.1 GB in total) and cached for "
          "later offline use. The app opens at http://localhost:8501."),
    ("S", "Appendix C: Skill taxonomy categories"),
    ("T", "Skills per category in the taxonomy", ["Category", "Skills"],
        [[c, n] for c, n in sorted(CATEGORIES.items(), key=lambda kv: -kv[1])], [4, 1.5]),
    ("S", "Appendix D: Sample top matches and gaps from the evaluation"),
    ("T", "Top three matches and main gaps per sample resume", ["Resume", "Top matches (score %)", "Main gaps"],
        [[c, "\n".join(f"{t[0]} ({t[2]})" for t in v["top"][:3]), ", ".join(g[0] for g in v["gaps"][:5])]
         for c, v in EVAL["cases"].items()], [1.8, 4.4, 3]),
]

SECTIONS = S
