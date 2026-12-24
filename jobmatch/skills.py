"""A small skills vocabulary and a matcher that finds those skills in free text.

Each skill has a canonical name, a category and the spellings people use for it
("Node.js", "nodejs", "node"). Matching is case-insensitive and respects word
boundaries, so "Java" is not found inside "JavaScript" and "R" is not listed at all
(it is too ambiguous in plain English).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Skill:
    name: str
    category: str
    aliases: tuple[str, ...]


def _s(name: str, category: str, *aliases: str) -> Skill:
    return Skill(name, category, (name.lower(), *(a.lower() for a in aliases)))


SKILLS: tuple[Skill, ...] = (
    # Languages
    _s("Python", "Languages"),
    _s("JavaScript", "Languages", "js", "es6"),
    _s("TypeScript", "Languages"),
    _s("Java", "Languages"),
    _s("C++", "Languages", "cpp"),
    _s("C#", "Languages", "csharp", ".net", "dotnet"),
    _s("Go", "Languages", "golang"),
    _s("Rust", "Languages"),
    _s("Kotlin", "Languages"),
    _s("Swift", "Languages"),
    _s("PHP", "Languages"),
    _s("Ruby", "Languages"),
    _s("SQL", "Languages"),
    _s("Bash", "Languages", "shell scripting"),
    # AI / ML
    _s("Machine Learning", "AI / ML", "ml"),
    _s("Deep Learning", "AI / ML"),
    _s("NLP", "AI / ML", "natural language processing"),
    _s("Computer Vision", "AI / ML"),
    _s("LLMs", "AI / ML", "llm", "large language model", "large language models"),
    _s("RAG", "AI / ML", "retrieval-augmented generation", "retrieval augmented generation"),
    _s("Prompt Engineering", "AI / ML"),
    _s("scikit-learn", "AI / ML", "sklearn"),
    _s("PyTorch", "AI / ML"),
    _s("TensorFlow", "AI / ML", "keras"),
    _s("Hugging Face", "AI / ML", "huggingface", "transformers"),
    _s("LangChain", "AI / ML"),
    _s("LlamaIndex", "AI / ML"),
    _s("Vector Databases", "AI / ML", "vector database", "pinecone", "faiss", "chromadb", "qdrant", "weaviate"),
    _s("MLOps", "AI / ML", "mlflow"),
    # Data
    _s("Pandas", "Data"),
    _s("NumPy", "Data"),
    _s("Data Analysis", "Data", "data analytics"),
    _s("Data Visualization", "Data", "matplotlib", "tableau", "power bi"),
    _s("PostgreSQL", "Data", "postgres"),
    _s("MySQL", "Data"),
    _s("MongoDB", "Data"),
    _s("Redis", "Data"),
    _s("Spark", "Data", "pyspark"),
    _s("ETL", "Data", "data pipelines", "data pipeline", "airflow"),
    # Frontend
    _s("HTML", "Frontend", "html5"),
    _s("CSS", "Frontend", "css3", "sass", "scss"),
    _s("React", "Frontend", "react.js", "reactjs"),
    _s("Next.js", "Frontend", "nextjs"),
    _s("Vue", "Frontend", "vue.js", "vuejs"),
    _s("Angular", "Frontend"),
    _s("Tailwind CSS", "Frontend", "tailwind"),
    _s("Responsive Design", "Frontend", "responsive web design"),
    _s("Accessibility", "Frontend", "a11y", "wcag"),
    # Backend
    _s("Node.js", "Backend", "nodejs", "node"),
    _s("Express", "Backend", "express.js", "expressjs"),
    _s("FastAPI", "Backend"),
    _s("Django", "Backend"),
    _s("Flask", "Backend"),
    _s("Spring Boot", "Backend", "spring"),
    _s("REST APIs", "Backend", "rest", "rest api", "restful", "restful apis"),
    _s("GraphQL", "Backend"),
    _s("Microservices", "Backend"),
    # DevOps & cloud
    _s("Docker", "DevOps & Cloud", "containers"),
    _s("Kubernetes", "DevOps & Cloud", "k8s"),
    _s("AWS", "DevOps & Cloud", "amazon web services"),
    _s("GCP", "DevOps & Cloud", "google cloud"),
    _s("Azure", "DevOps & Cloud"),
    _s("CI/CD", "DevOps & Cloud", "ci", "github actions", "continuous integration"),
    _s("Linux", "DevOps & Cloud"),
    _s("Terraform", "DevOps & Cloud"),
    # Practices & tools
    _s("Git", "Practices", "github", "gitlab"),
    _s("Testing", "Practices", "unit testing", "pytest", "jest", "tdd"),
    _s("Agile", "Practices", "scrum"),
    _s("Open Source", "Practices", "open-source"),
    _s("Communication", "Practices", "written communication"),
)


@cache
def _pattern(alias: str) -> re.Pattern[str]:
    # Word-ish boundaries that also treat "+", "#" and "." as part of a token,
    # so "c++" and "node.js" match whole, and "java" does not match "javascript".
    return re.compile(rf"(?<![\w+#.]){re.escape(alias)}(?![\w+#]|\.\w)")


def extract_skills(text: str) -> set[str]:
    """Return the canonical names of every known skill mentioned in ``text``."""
    lowered = text.lower()
    return {skill.name for skill in SKILLS if any(_pattern(a).search(lowered) for a in skill.aliases)}


CATEGORY = {skill.name: skill.category for skill in SKILLS}
