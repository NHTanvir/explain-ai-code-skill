import csv
import io
from pathlib import Path

import pytest

from flashcards import MissingSectionError, main, parse_qa, to_csv

DOC = """# Explain: retry logic

## Decisions

Q: this is not in the Q&A section
A: and must be ignored

## Q&A

Q: Why does `fetch` retry 3 times, not 5?
A: Likely to cap latency at about 3 s, see D1, src/net.py:12.

**Q2:** What happens when the "token" is empty, or missing?
**A2:** It raises, see D2.
The caller logs it first.

Q: Unanswered question

## Notes

Q: also ignored
A: yes
"""


def test_parse_qa_reads_only_the_section() -> None:
    pairs = parse_qa(DOC)
    assert len(pairs) == 2
    assert pairs[0][0].startswith("Why does `fetch`")
    assert pairs[1][1] == "It raises, see D2.\nThe caller logs it first."


def test_flashcards_csv_quoting() -> None:
    pairs = parse_qa(DOC)
    text = to_csv(pairs, "explain-ai-code retry")
    rows = list(csv.reader(io.StringIO(text)))
    assert rows[1][0] == 'What happens when the "token" is empty, or missing?'
    assert rows[1][1] == "It raises, see D2.\nThe caller logs it first."
    assert rows[1][2] == "explain-ai-code retry"
    assert '""token""' in text


def test_flashcards_requires_qa_section(tmp_path: Path) -> None:
    with pytest.raises(MissingSectionError):
        parse_qa("# Title\n\n## Decisions\n")
    doc = tmp_path / "no-qa.md"
    doc.write_text("# Title\n", encoding="utf-8")
    assert main([str(doc)]) == 1


def test_flashcards_cli_writes_csv(tmp_path: Path) -> None:
    doc = tmp_path / "2026-12-13-retry-logic.md"
    doc.write_text(DOC, encoding="utf-8")
    assert main([str(doc)]) == 0
    rows = list(csv.reader(io.StringIO(doc.with_suffix(".csv").read_text(encoding="utf-8"))))
    assert len(rows) == 2
    assert rows[0][2] == "explain-ai-code 2026-12-13-retry-logic"
