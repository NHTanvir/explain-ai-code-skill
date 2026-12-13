"""Find functions, classes and exported constants in source lines with regexes."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

LANGUAGES: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".php": "php",
}

_JS = [
    ("function", r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)"),
    ("class", r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)"),
    (
        "function",
        r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>",
    ),
    ("constant", r"^\s*export\s+const\s+([A-Z][A-Z0-9_]*)\s*="),
    ("type", r"^\s*(?:export\s+)?(?:interface|type|enum)\s+([A-Za-z_$][\w$]*)"),
]

PATTERNS: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    "python": [
        ("function", re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)")),
        ("class", re.compile(r"^\s*class\s+([A-Za-z_]\w*)")),
        ("constant", re.compile(r"^([A-Z][A-Z0-9_]*)\s*(?::[^=]+)?=(?!=)")),
    ],
    "javascript": [(k, re.compile(p)) for k, p in _JS if k != "type"],
    "typescript": [(k, re.compile(p)) for k, p in _JS],
    "go": [
        ("function", re.compile(r"^func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)")),
        ("type", re.compile(r"^type\s+([A-Za-z_]\w*)\s+(?:struct|interface)")),
        ("constant", re.compile(r"^const\s+([A-Za-z_]\w*)\s*(?:[\w.]+\s*)?=")),
    ],
    "rust": [
        ("function", re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+([A-Za-z_]\w*)")),
        ("type", re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:struct|enum|trait)\s+([A-Za-z_]\w*)")),
        ("constant", re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:const|static)\s+([A-Z][A-Z0-9_]*)\s*:")),
    ],
    "java": [
        (
            "class",
            re.compile(
                r"^\s*(?:(?:public|private|protected|abstract|final|static)\s+)*(?:class|interface|enum|record)\s+([A-Za-z_]\w*)"
            ),
        ),
        (
            "function",
            re.compile(
                r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized)\s+)+[\w<>\[\],\s]+?\s+([a-z_]\w*)\s*\("
            ),
        ),
        (
            "constant",
            re.compile(r"^\s*(?:(?:public|private|protected)\s+)?static\s+final\s+[\w<>\[\]]+\s+([A-Z][A-Z0-9_]*)\s*="),
        ),
    ],
    "php": [
        (
            "function",
            re.compile(r"^\s*(?:(?:public|private|protected|static|final|abstract)\s+)*function\s+&?\s*([A-Za-z_]\w*)"),
        ),
        (
            "class",
            re.compile(r"^\s*(?:(?:abstract|final|readonly)\s+)*(?:class|interface|trait|enum)\s+([A-Za-z_]\w*)"),
        ),
        ("constant", re.compile(r"^\s*(?:(?:public|private|protected)\s+)?const\s+([A-Z][A-Z0-9_]*)\s*=")),
    ],
}


@dataclass(frozen=True)
class Symbol:
    name: str
    kind: str
    line: int


def language_for(path: str) -> str | None:
    return LANGUAGES.get(Path(path).suffix.lower())


def find_symbols(lines: list[str], language: str, start: int = 1) -> list[Symbol]:
    patterns = PATTERNS.get(language, [])
    found: list[Symbol] = []
    for offset, text in enumerate(lines):
        for kind, pattern in patterns:
            match = pattern.match(text)
            if match:
                found.append(Symbol(match.group(1), kind, start + offset))
                break
    return found


def find_in_file(path: str) -> list[Symbol]:
    language = language_for(path)
    if language is None:
        return []
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return find_symbols(text.splitlines(), language)


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: symbols.py FILE [FILE ...]", file=sys.stderr)
        return 2
    for path in argv:
        for sym in find_in_file(path):
            print(f"{Path(path).as_posix()}:{sym.line}\t{sym.kind}\t{sym.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
