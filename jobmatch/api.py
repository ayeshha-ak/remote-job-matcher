"""FastAPI app: a JSON API for matching plus the static web interface."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__
from .matcher import Job, rank_jobs
from .skills import CATEGORY, extract_skills

STATIC = Path(__file__).parent / "static"
SAMPLE_JOBS = Path(__file__).parent / "sample_jobs.json"

app = FastAPI(
    title="Remote Job Matcher",
    version=__version__,
    description="Rank job posts against a CV with scikit-learn and explain every score.",
)


class JobIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=20_000)
    company: str = Field(default="", max_length=200)
    location: str = Field(default="Remote", max_length=200)
    url: str = Field(default="", max_length=500)


class MatchRequest(BaseModel):
    cv: str = Field(min_length=1, max_length=20_000)
    jobs: list[JobIn] = Field(min_length=1, max_length=50)


class SkillsRequest(BaseModel):
    text: str = Field(max_length=20_000)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/api/sample-jobs")
def sample_jobs() -> list[dict]:
    """Example job posts (fictional companies) for trying the app."""
    return json.loads(SAMPLE_JOBS.read_text(encoding="utf-8"))


@app.post("/api/skills")
def skills(request: SkillsRequest) -> list[dict]:
    """The skills found in a piece of text, grouped by category."""
    return [{"name": s, "category": CATEGORY[s]} for s in sorted(extract_skills(request.text))]


@app.post("/api/match")
def match(request: MatchRequest) -> dict:
    jobs = [Job(**job.model_dump()) for job in request.jobs]
    try:
        matches = rank_jobs(request.cv, jobs)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return {
        "cv_skills": [{"name": s, "category": CATEGORY[s]} for s in sorted(extract_skills(request.cv))],
        "results": [m.to_dict() for m in matches],
    }


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
