from fastapi.testclient import TestClient

from jobmatch.api import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_sample_jobs_are_served():
    jobs = client.get("/api/sample-jobs").json()
    assert len(jobs) >= 5
    assert all({"title", "description", "company"} <= job.keys() for job in jobs)


def test_skills_endpoint():
    response = client.post("/api/skills", json={"text": "Python and React"})
    assert response.json() == [
        {"name": "Python", "category": "Languages"},
        {"name": "React", "category": "Frontend"},
    ]


def test_match_ranks_sample_jobs_for_an_ml_cv():
    jobs = client.get("/api/sample-jobs").json()
    cv = "Python, scikit-learn, Pandas, NumPy, SQL, pytest, Git, FastAPI and Docker. Built machine learning models."
    response = client.post("/api/match", json={"cv": cv, "jobs": jobs})
    assert response.status_code == 200
    body = response.json()
    assert body["results"][0]["title"] == "Junior Machine Learning Engineer"
    assert len(body["results"]) == len(jobs)
    scores = [r["score"] for r in body["results"]]
    assert scores == sorted(scores, reverse=True)
    assert {"name": "Python", "category": "Languages"} in body["cv_skills"]


def test_match_validates_input():
    assert client.post("/api/match", json={"cv": "", "jobs": []}).status_code == 422
    whitespace = client.post("/api/match", json={"cv": "   ", "jobs": [{"title": "t", "description": "d"}]})
    assert whitespace.status_code == 422
    assert whitespace.json()["detail"] == "the CV is empty"


def test_web_interface_is_served():
    page = client.get("/")
    assert page.status_code == 200
    assert "Remote Job Matcher" in page.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/styles.css").status_code == 200
