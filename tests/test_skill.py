import re
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / "skills" / "explain-ai-code"
TOKEN_BUDGET = 1200


def estimate_tokens(text: str) -> int:
    return max(len(text) // 4, round(len(text.split()) * 1.33))


def test_skill_validates() -> None:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md needs YAML frontmatter"
    fields = dict(line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    assert fields["name"].strip() == "explain-ai-code"
    assert 20 < len(fields["description"].strip()) <= 1024
    assert estimate_tokens(text) <= TOKEN_BUDGET


def test_skill_covers_three_modes_and_guardrails() -> None:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    for heading in ("### explain", "### quiz", "### interview"):
        assert heading in text
    assert "likely" in text
    assert "scripts/scope.py" in text
    assert "docs/explain/" in text


def test_template_has_required_sections() -> None:
    text = (SKILL_DIR / "templates" / "explain.md").read_text(encoding="utf-8")
    for section in ("## Decisions", "## Trade-offs", "## Risky lines", "## Open questions", "## Q&A"):
        assert section in text
