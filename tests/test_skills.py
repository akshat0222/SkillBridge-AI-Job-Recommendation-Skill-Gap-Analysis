from jobmatch.skills import extract_skills, normalize, normalize_many


def test_extracts_common_skills():
    text = "Built REST APIs with Flask and FastAPI, deployed on AWS using Docker and k8s. Strong in Python, SQL and ML."
    found = set(extract_skills(text))
    assert {"Flask", "FastAPI", "AWS", "Docker", "Kubernetes", "Python", "SQL", "Machine Learning", "REST API"} <= found


def test_ambiguous_words_need_proper_case():
    assert "Go" not in extract_skills("I will go to the office and rest for a while")
    assert "Go" in extract_skills("Languages: Go, Rust")
    assert "C" in extract_skills("Languages: C, C++, Java")
    assert "C++" in extract_skills("Languages: C, C++, Java")
    assert "TensorFlow" not in extract_skills("Ranked documents with TF-IDF")


def test_normalize_portal_tags():
    assert normalize("Amazon Web Services (AWS)") == "AWS"
    assert normalize("RESTful APIs") == "REST API"
    assert normalize("reactjs") == "React"
    assert normalize("Underwater basket weaving") is None
    assert normalize_many(["python", "Python3", "Django", "django"]) == ["Python", "Django"]
