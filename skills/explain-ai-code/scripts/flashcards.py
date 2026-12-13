"""Export the Q&A section of an explain doc to an Anki-importable CSV (front, back, tags)."""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

SECTION = re.compile(r"^##\s+Q&A\s*$", re.IGNORECASE)
NEXT_SECTION = re.compile(r"^#{1,2}\s+\S")
QUESTION = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?Q(?:\d+)?(?:\*\*)?\s*[:.](?:\*\*)?\s*(.*)$")
ANSWER = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?A(?:\d+)?(?:\*\*)?\s*[:.](?:\*\*)?\s*(.*)$")


class MissingSectionError(ValueError):
    pass


def parse_qa(markdown: str) -> list[tuple[str, str]]:
    lines = markdown.splitlines()
    start = next((i for i, line in enumerate(lines) if SECTION.match(line)), None)
    if start is None:
        raise MissingSectionError("no '## Q&A' section found")
    pairs: list[tuple[str, str]] = []
    question: list[str] | None = None
    answer: list[str] | None = None

    def flush() -> None:
        if question is not None and answer is not None:
            front, back = "\n".join(question).strip(), "\n".join(answer).strip()
            if front and back:
                pairs.append((front, back))

    for line in lines[start + 1 :]:
        if NEXT_SECTION.match(line):
            break
        q_match, a_match = QUESTION.match(line), ANSWER.match(line)
        if q_match:
            flush()
            question, answer = [q_match.group(1)], None
        elif a_match and question is not None:
            answer = [a_match.group(1)]
        elif answer is not None:
            answer.append(line.strip())
        elif question is not None:
            question.append(line.strip())
    flush()
    return pairs


def to_csv(pairs: list[tuple[str, str]], tags: str) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    for front, back in pairs:
        writer.writerow([front, back, tags])
    return buffer.getvalue()


def default_tags(path: Path) -> str:
    slug = re.sub(r"[^\w-]+", "-", path.stem).strip("-").lower()
    return f"explain-ai-code {slug}".strip()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("doc", help="explain doc, e.g. docs/explain/2026-12-13-auth.md")
    parser.add_argument("-o", "--output", help="CSV path (default: next to the doc)")
    parser.add_argument("--tags", help="space-separated Anki tags")
    args = parser.parse_args(argv)
    doc = Path(args.doc)
    try:
        pairs = parse_qa(doc.read_text(encoding="utf-8"))
    except MissingSectionError as exc:
        print(f"flashcards.py: {exc} in {doc.as_posix()}", file=sys.stderr)
        return 1
    if not pairs:
        print(f"flashcards.py: the Q&A section in {doc.as_posix()} has no Q:/A: pairs", file=sys.stderr)
        return 1
    output = Path(args.output) if args.output else doc.with_suffix(".csv")
    output.write_text(to_csv(pairs, args.tags or default_tags(doc)), encoding="utf-8", newline="")
    print(f"wrote {len(pairs)} cards to {output.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
