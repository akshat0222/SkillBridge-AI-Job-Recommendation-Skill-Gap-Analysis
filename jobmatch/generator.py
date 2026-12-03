import re
from functools import lru_cache

from .ats import NUMBER, STRONG_VERBS, WEAK_STARTS
from .config import GEN_MODEL
from .skills import category_of, get

TEMPLATES = {
    "Programming": [
        "How does memory management work in {skill}, and how have you avoided leaks or slowdowns?",
        "Walk me through a tricky bug you fixed in {skill}. How did you find the root cause?",
        "Which {skill} features do you use to keep code readable and testable?",
    ],
    "Web Development": [
        "How would you structure a production {skill} project so it stays maintainable as it grows?",
        "How do you handle authentication, validation and error handling in {skill}?",
        "What performance problems have you hit with {skill}, and how did you fix them?",
    ],
    "Databases": [
        "How would you find and fix a slow query in {skill}?",
        "Explain indexing in {skill}. When can an index hurt performance?",
        "How do you design a schema in {skill} for a feature with many-to-many relationships?",
    ],
    "AI / ML": [
        "How do you detect and handle overfitting when working with {skill}?",
        "Describe how you would take a {skill} model from notebook to production.",
        "Which metrics would you choose to evaluate a {skill} solution on imbalanced data, and why?",
    ],
    "Data": [
        "Walk me through how you would use {skill} to answer a vague business question.",
        "How do you check data quality before trusting an analysis built with {skill}?",
        "Describe an insight you found using {skill} and how it changed a decision.",
    ],
    "Cloud & DevOps": [
        "How would you design a zero-downtime deployment using {skill}?",
        "What would you monitor and alert on for a service running with {skill}?",
        "How do you keep secrets and credentials safe when working with {skill}?",
    ],
    "Testing": [
        "How do you decide what to automate versus test manually when using {skill}?",
        "How do you keep a {skill} test suite fast and free of flaky tests?",
    ],
    "CS Fundamentals": [
        "Explain the {skill} concepts you rely on most often in day-to-day coding.",
        "How would you apply {skill} to find duplicates in a 10 GB file?",
    ],
}
GENERIC = [
    "What is the most complex thing you have built with {skill}, and what would you do differently now?",
    "How did you learn {skill}, and how do you keep up with changes in it?",
]
BEHAVIORAL = [
    ("Tell me about a time you had to learn something new quickly to deliver a project.", "Use STAR: situation, task, action, result with a number."),
    ("Describe a disagreement with a teammate and how you resolved it.", "Show listening, a data-driven argument and the final outcome."),
    ("Why do you want this role at our company?", "Connect 2 of your matched skills to the company's product or mission."),
]
VERB_HINTS = [
    (r"\b(dashboard|app|website|api|tool|platform|system|bot)\b", "Built"),
    (r"\b(model|predict|classif|train|accuracy)", "Developed"),
    (r"\b(analy|insight|report|data)", "Analyzed"),
    (r"\b(automat|script|pipeline)", "Automated"),
    (r"\b(design|ui|ux|figma)", "Designed"),
    (r"\b(lead|team|mentor|coordinat)", "Led"),
    (r"\b(improv|optimi|speed|faster|reduc)", "Optimized"),
    (r"\b(test|qa|bug)", "Tested"),
    (r"\b(deploy|cloud|aws|docker)", "Deployed"),
]
IRREGULAR = {
    "building": "Built", "making": "Made", "writing": "Wrote", "leading": "Led", "running": "Ran", "teaching": "Taught",
    "selling": "Sold", "driving": "Drove", "setting": "Set", "getting": "Got", "keeping": "Kept", "taking": "Took",
    "giving": "Gave", "finding": "Found", "holding": "Held", "bringing": "Brought", "choosing": "Chose", "beginning": "Began",
}
LIST_PREFIX = re.compile(r"^\s*(?:[-*•]|\d+[.)]|[a-z][.)])\s*", re.I)
QUESTION = re.compile(r"([A-Z][^?\"“”\n:]{25,320}\?)")


@lru_cache(maxsize=1)
def _model():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(GEN_MODEL)
    model = AutoModelForCausalLM.from_pretrained(GEN_MODEL, dtype=torch.float32)
    model.eval()
    return tokenizer, model


def chat(system: str, user: str, max_new_tokens: int = 160) -> str:
    import torch

    tokenizer, model = _model()
    prompt = tokenizer.apply_chat_template(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        add_generation_prompt=True, tokenize=False,
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    with torch.no_grad():
        output = model.generate(
            **inputs, max_new_tokens=max_new_tokens, do_sample=True, temperature=0.7, top_p=0.9,
            repetition_penalty=1.1, pad_token_id=tokenizer.eos_token_id,
        )
    return tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def lines_of(text: str) -> list:
    cleaned = []
    for line in text.splitlines():
        line = LIST_PREFIX.sub("", line.replace("**", "")).strip().strip("\"“”")
        if line and not line.lower().startswith(("answer", "- answer", "note")):
            cleaned.append(line)
    return cleaned


def interview_questions(job, n_skills: int = 4, use_model: bool = True) -> list:
    skills = [s for s in job.skills if not ((k := get(s)) and k.is_soft)][:n_skills]
    questions = []
    for i, skill in enumerate(skills):
        pool = TEMPLATES.get(category_of(skill), GENERIC)
        questions.append(("Technical", pool[i % len(pool)].format(skill=skill), f"Anchor your answer in a real project that used {skill}."))
    if use_model and skills:
        seen = {q[1] for q in questions}
        generated = []
        for _ in range(2):
            reply = chat(
                "You are a senior technical interviewer.",
                f"Write 5 interview questions for a {job.title} role that test {', '.join(skills)}. "
                "Mix conceptual and scenario questions. One question per line, no numbering, no answers.",
            )
            for question in QUESTION.findall(reply.replace("**", "")):
                question = question.strip()
                if question not in seen and len(question.split()) >= 6:
                    generated.append(question)
                    seen.add(question)
            if generated:
                break
        questions += [("AI-generated", q, "Explain the concept, then give a concrete example from your work.") for q in generated[:5]]
    questions += [("Behavioral", q, tip) for q, tip in BEHAVIORAL]
    return questions


def to_past(word: str) -> str:
    lower = word.lower()
    if lower in IRREGULAR:
        return IRREGULAR[lower]
    if lower.endswith("ing") and len(lower) > 5:
        return (lower[:-3] + "ed").capitalize()
    return word.capitalize()


def rule_rewrite(bullet: str) -> str:
    text = bullet.strip().rstrip(".")
    lowered = text.lower()
    for phrase in WEAK_STARTS:
        if lowered.startswith(phrase):
            text = text[len(phrase):].strip(" :,-")
            break
    words = text.split()
    if not words:
        return bullet
    first = words[0].lower()
    if first.endswith("ing") and len(first) > 5:
        text = " ".join([to_past(words[0])] + words[1:])
    elif first in STRONG_VERBS:
        text = text[0].upper() + text[1:]
    else:
        verb = next((v for pattern, v in VERB_HINTS if re.search(pattern, text, re.I)), "Delivered")
        text = f"{verb} {text[0].lower() + text[1:]}"
    if not NUMBER.search(text):
        text += ", improving [metric] by [X%]"
    return text + "."


def _stems(text: str) -> set:
    return {w[:5] for w in re.findall(r"[a-z0-9+#]+", text.lower()) if len(w) > 3 and w not in {"with", "using", "from", "that", "into", "responsible", "worked"}}


def keeps_facts(original: str, rewrite: str, threshold: float = 0.5) -> bool:
    source = _stems(original)
    return not source or len(source & _stems(rewrite)) / len(source) >= threshold


def improve_bullet(bullet: str, use_model: bool = True) -> list:
    options = [rule_rewrite(bullet)]
    if use_model:
        reply = chat(
            "You are an expert resume writer.",
            "Rewrite this resume bullet to be concise and impactful. Start with a strong past-tense action verb, "
            "keep every fact and do not invent numbers. Give 3 alternatives, one per line.\n"
            f"Bullet: {bullet}",
            max_new_tokens=120,
        )
        for line in lines_of(reply):
            if 4 <= len(line.split()) <= 40 and line.lower().rstrip(".") != bullet.lower().rstrip(".") and keeps_facts(bullet, line):
                options.append(line[0].upper() + line[1:].rstrip(".") + ".")
    return list(dict.fromkeys(options))[:4]


def cover_letter(job, matched: list, missing: list, years: float, use_model: bool = True) -> str:
    strengths = ", ".join(matched[:4]) or "problem solving and quick learning"
    experience = f"{years:g}+ years of hands-on experience" if years >= 1 else "hands-on project and internship experience"
    motivation = ""
    if use_model:
        reply = chat(
            "You write concise, honest cover letters.",
            f"Write one sentence (max 35 words) explaining why a candidate with {strengths} skills is a good fit "
            f"for a {job.title} role at {job.company}. Write in first person. Do not invent facts.",
            max_new_tokens=70,
        )
        motivation = " ".join(lines_of(reply))
    learning = f" I am currently deepening my skills in {', '.join(missing[:2])} so I can contribute from day one." if missing else ""
    return (
        f"Dear Hiring Manager,\n\n"
        f"I am writing to apply for the {job.title} position at {job.company}. With {experience} in {strengths}, "
        f"I believe I can add value to your team quickly. {motivation}\n\n"
        f"In my recent work I have used {strengths} to build practical solutions, and I enjoy turning requirements into "
        f"reliable, well-tested results.{learning}\n\n"
        f"I would welcome the chance to discuss how my background fits your needs. Thank you for your time and consideration.\n\n"
        f"Sincerely,\n[Your Name]"
    )
