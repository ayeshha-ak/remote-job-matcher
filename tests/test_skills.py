import pytest

from jobmatch.skills import CATEGORY, SKILLS, extract_skills


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I write Python and SQL every day.", {"Python", "SQL"}),
        ("Built APIs with node.js and Express", {"Node.js", "Express"}),
        ("Experience with C++ and C#", {"C++", "C#"}),
        ("React, Next.js and Tailwind", {"React", "Next.js", "Tailwind CSS"}),
        ("retrieval-augmented generation with LLMs", {"RAG", "LLMs"}),
    ],
)
def test_finds_skills_and_aliases(text, expected):
    assert extract_skills(text) == expected


def test_java_is_not_found_inside_javascript():
    assert extract_skills("Senior JavaScript developer") == {"JavaScript"}


def test_matching_ignores_case():
    assert extract_skills("PYTHON, docker and KUBERNETES") == {"Python", "Docker", "Kubernetes"}


def test_a_word_containing_a_skill_does_not_match():
    # "Gopher", "Swiftly" and "Rusty" contain skill names but are not mentions of them.
    assert extract_skills("A gopher moved swiftly past the rusty gate") == set()


def test_empty_text_has_no_skills():
    assert extract_skills("") == set()


def test_every_skill_has_a_category_and_unique_name():
    names = [skill.name for skill in SKILLS]
    assert len(names) == len(set(names))
    assert set(CATEGORY) == set(names)
    assert all(skill.category for skill in SKILLS)
