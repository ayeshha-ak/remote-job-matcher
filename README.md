# Remote Job Matcher

[![CI](https://github.com/ayeshha-ak/remote-job-matcher/actions/workflows/ci.yml/badge.svg)](https://github.com/ayeshha-ak/remote-job-matcher/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-f7931e)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

**Paste your CV, add job posts, and see which remote roles fit you best, with every score explained.**

Most job boards rank by keywords and never say why. Remote Job Matcher scores each post against your CV with a
transparent formula, then shows the skills you already have, the skills you'd need to learn, and the words your CV
and the post share. It's a small, complete ML web app: a scikit-learn model behind a FastAPI service, a plain
HTML/CSS/JavaScript front end, tests, Docker and CI.

## Features

- **Explainable ranking.** Each match shows a 0–100 score, skill coverage, text similarity, matched skills, skills
  to learn and the shared keywords behind the score.
- **Skill extraction.** A curated vocabulary of 70+ skills in 7 categories (languages, AI/ML, data, frontend,
  backend, DevOps and cloud, practices), with aliases such as `nodejs` → *Node.js* and `sklearn` → *scikit-learn*.
  Matching respects word boundaries, so *Java* is not found inside *JavaScript*.
- **Web interface.** Paste a CV, load sample jobs or add your own, and see results instantly. Responsive, keyboard
  friendly, with light and dark themes.
- **JSON API** with interactive OpenAPI docs at `/docs`.
- **Production basics.** Input validation, a non-root Docker image, CI that lints, tests and smoke-tests the
  container, and 100% test coverage.

## How the score works

```text
score = 100 × (0.7 × skill coverage + 0.3 × min(1, text similarity / 0.5))
```

| Signal | What it measures | How |
| --- | --- | --- |
| **Skill coverage** (70%) | Share of the skills a job asks for that your CV mentions | Vocabulary matching in `jobmatch/skills.py` |
| **Text similarity** (30%) | Shared wording beyond known skills | Cosine similarity of TF-IDF vectors (unigrams and bigrams, English stop words removed) |

Raw cosine similarity between a CV and a job post rarely goes above about 0.5, so it's scaled before mixing. Skills
carry most of the weight because they're what a recruiter checks first; text similarity breaks ties and picks up
domain words such as *churn* or *payments*. The weights live as constants at the top of `jobmatch/matcher.py`.

## Quick start

### Run locally

```bash
git clone https://github.com/ayeshha-ak/remote-job-matcher.git
cd remote-job-matcher
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install .
uvicorn jobmatch.api:app --reload
```

Open <http://localhost:8000>, click **Use a sample CV**, then **Load sample jobs** and **Find my best matches**.

### Run with Docker

```bash
docker build -t remote-job-matcher .
docker run -p 8000:8000 remote-job-matcher
```

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/match` | Rank jobs against a CV |
| `POST` | `/api/skills` | Skills found in a piece of text |
| `GET` | `/api/sample-jobs` | Example job posts (fictional companies) |
| `GET` | `/api/health` | Health check |

```bash
curl -s localhost:8000/api/match -H 'Content-Type: application/json' -d '{
  "cv": "Python developer: scikit-learn, Pandas, FastAPI, Docker.",
  "jobs": [
    {"title": "ML Engineer", "description": "Python, scikit-learn and Pandas. Deploy with Docker on AWS."},
    {"title": "Frontend Developer", "description": "React, TypeScript, HTML and CSS."}
  ]
}'
```

```json
{
  "cv_skills": [{"name": "Docker", "category": "DevOps & Cloud"}, "..."],
  "results": [
    {
      "title": "ML Engineer",
      "score": 68,
      "skill_coverage": 0.667,
      "matched_skills": [{"name": "Docker", "category": "DevOps & Cloud"}, "..."],
      "missing_skills": [
        {"name": "AWS", "category": "DevOps & Cloud"},
        {"name": "Machine Learning", "category": "AI / ML"}
      ],
      "shared_keywords": ["scikit learn", "learn pandas", "python", "docker"]
    },
    "..."
  ]
}
```

"ML" in the job title counts as the *Machine Learning* skill, which this CV never names, so it shows up as a skill
to learn.

## Project structure

```text
jobmatch/
  skills.py          skill vocabulary and extraction (regex, word boundaries)
  matcher.py         TF-IDF + skill-coverage ranking and explanations
  api.py             FastAPI routes and static file serving
  sample_jobs.json   example job posts (fictional companies)
  static/            web interface: index.html, styles.css, app.js
tests/               pytest suite for skills, matcher and API
Dockerfile           slim, non-root image
.github/workflows/   CI: lint, tests on Python 3.10–3.13, Docker smoke test
```

## Development

```bash
pip install -e ".[dev]"
pytest --cov=jobmatch            # 25 tests, 100% coverage
ruff check . && ruff format --check .
```

## Limitations and next steps

- The skill vocabulary is hand-made and English-only; unknown skills only count through text similarity.
- TF-IDF knows words, not meaning ("ML" and "statistical modelling" don't match). Sentence embeddings are a natural
  next step.
- Next ideas: upload a PDF CV, fetch jobs from public remote-job feeds, and weight must-have vs nice-to-have skills.

## About

Built by [Ayesha Kanwal](https://github.com/ayeshha-ak) as a portfolio project while looking for remote software
roles. Developed with the help of an AI coding assistant (Claude); every change is checked by the test suite and CI.
The sample job posts are invented and the company names are fictional.

Released under the [MIT License](LICENSE).
