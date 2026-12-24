import pytest

from jobmatch.matcher import Job, rank_jobs

CV = "Python developer. I build machine learning models with scikit-learn and Pandas, and REST APIs with FastAPI."

ML_JOB = Job(
    "Machine Learning Engineer",
    "Train machine learning models in Python with scikit-learn and Pandas. Serve them with FastAPI.",
    company="Example ML",
)
FRONTEND_JOB = Job("Frontend Developer", "Build interfaces with React, TypeScript, HTML and CSS.", company="Example UI")


def test_the_closer_job_ranks_first():
    results = rank_jobs(CV, [FRONTEND_JOB, ML_JOB])
    assert [m.job.title for m in results] == ["Machine Learning Engineer", "Frontend Developer"]
    assert results[0].score > results[1].score


def test_matched_and_missing_skills_are_explained():
    (ml,) = rank_jobs(CV, [ML_JOB])
    assert ml.matched_skills == ["FastAPI", "Machine Learning", "Pandas", "Python", "scikit-learn"]
    assert ml.missing_skills == []
    assert ml.skill_coverage == 1.0
    assert ml.shared_keywords, "shared keywords should explain the text similarity"


def test_missing_skills_lower_the_coverage():
    job = Job("Backend Developer", "Python and FastAPI with Docker and Kubernetes.")
    (match,) = rank_jobs(CV, [job])
    assert match.matched_skills == ["FastAPI", "Python"]
    assert match.missing_skills == ["Docker", "Kubernetes"]
    assert match.skill_coverage == 0.5


def test_scores_stay_between_0_and_100():
    results = rank_jobs(CV, [ML_JOB, FRONTEND_JOB, Job("Chef", "Cook Italian food in a busy kitchen.")])
    assert all(0 <= m.score <= 100 for m in results)
    assert results[-1].job.title == "Chef"
    assert results[-1].skill_coverage == 0.0


def test_a_job_with_no_known_skills_relies_on_text_similarity():
    (match,) = rank_jobs("I love cooking Italian food.", [Job("Chef", "Cook Italian food in a busy kitchen.")])
    assert match.skill_coverage == 0.0
    assert match.text_similarity > 0
    assert match.score > 0


def test_empty_cv_is_rejected():
    with pytest.raises(ValueError, match="empty"):
        rank_jobs("   ", [ML_JOB])


def test_no_jobs_gives_no_results():
    assert rank_jobs(CV, []) == []


def test_to_dict_includes_categories():
    (ml,) = rank_jobs(CV, [ML_JOB])
    data = ml.to_dict()
    assert data["title"] == "Machine Learning Engineer"
    assert {"name": "Python", "category": "Languages"} in data["matched_skills"]
    assert 0 <= data["score"] <= 100


def test_shared_keywords_do_not_repeat_each_other():
    (ml,) = rank_jobs(CV, [ML_JOB])
    words = [set(k.split()) for k in ml.shared_keywords]
    for i, a in enumerate(words):
        for b in words[i + 1 :]:
            assert not (a <= b or b <= a), ml.shared_keywords
