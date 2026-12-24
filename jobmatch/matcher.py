"""Rank job posts against a CV and explain each score.

The score combines two signals:

* **Skill coverage** (70%): the share of the skills a job asks for that the CV also
  mentions, using the vocabulary in :mod:`jobmatch.skills`.
* **Text similarity** (30%): cosine similarity of TF-IDF vectors of the CV and the job
  post, which rewards shared wording that the vocabulary does not know about.

Every result lists the matched and missing skills and the keywords that contributed
most to the text similarity, so the ranking can be checked by a person.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .skills import CATEGORY, extract_skills

SKILL_WEIGHT = 0.7
TEXT_WEIGHT = 0.3
# Cosine similarity between a CV and a job post rarely goes above ~0.5, so it is
# scaled up before mixing; anything at or above TEXT_SATURATION counts as full marks.
TEXT_SATURATION = 0.5


@dataclass(frozen=True)
class Job:
    title: str
    description: str
    company: str = ""
    location: str = "Remote"
    url: str = ""


@dataclass(frozen=True)
class Match:
    job: Job
    score: int  # 0-100
    skill_coverage: float  # 0-1
    text_similarity: float  # 0-1 (raw cosine)
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    shared_keywords: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "title": self.job.title,
            "company": self.job.company,
            "location": self.job.location,
            "url": self.job.url,
            "score": self.score,
            "skill_coverage": round(self.skill_coverage, 3),
            "text_similarity": round(self.text_similarity, 3),
            "matched_skills": [{"name": s, "category": CATEGORY[s]} for s in self.matched_skills],
            "missing_skills": [{"name": s, "category": CATEGORY[s]} for s in self.missing_skills],
            "shared_keywords": self.shared_keywords,
        }


def rank_jobs(cv: str, jobs: list[Job], top_keywords: int = 6) -> list[Match]:
    """Score every job against ``cv`` and return the matches, best first."""
    if not cv.strip():
        raise ValueError("the CV is empty")
    if not jobs:
        return []

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, min_df=1)
    matrix = vectorizer.fit_transform([cv, *(f"{j.title}\n{j.description}" for j in jobs)])
    vocabulary = np.asarray(vectorizer.get_feature_names_out())
    cv_vector = matrix[0].toarray().ravel()

    cv_skills = extract_skills(cv)
    matches = []
    for i, job in enumerate(jobs, start=1):
        job_vector = matrix[i].toarray().ravel()
        # Rows are L2-normalised by TfidfVectorizer, so the dot product is the cosine.
        contributions = cv_vector * job_vector
        similarity = float(contributions.sum())
        top = _distinct_keywords(vocabulary, contributions, top_keywords)

        job_skills = extract_skills(f"{job.title}\n{job.description}")
        matched = sorted(job_skills & cv_skills)
        missing = sorted(job_skills - cv_skills)
        coverage = len(matched) / len(job_skills) if job_skills else 0.0

        text_score = min(1.0, similarity / TEXT_SATURATION)
        score = round(100 * (SKILL_WEIGHT * coverage + TEXT_WEIGHT * text_score))
        matches.append(Match(job, score, coverage, similarity, matched, missing, top))

    return sorted(matches, key=lambda m: (-m.score, -m.text_similarity, m.job.title))


def _distinct_keywords(vocabulary: np.ndarray, contributions: np.ndarray, limit: int) -> list[str]:
    """The terms that add most to the similarity, skipping ones already covered by a chosen term.

    With bigrams enabled, "machine", "learning" and "machine learning" would otherwise all appear.
    """
    chosen: list[str] = []
    for k in np.argsort(contributions)[::-1]:
        if contributions[k] <= 0 or len(chosen) == limit:
            break
        words = set(vocabulary[k].split())
        if any(words <= set(c.split()) or set(c.split()) <= words for c in chosen):
            continue
        chosen.append(str(vocabulary[k]))
    return chosen
