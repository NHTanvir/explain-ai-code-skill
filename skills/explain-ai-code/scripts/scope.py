"""Collect the facts about a code change: files, line counts, new symbols, imports, tests, hunks."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from symbols import Symbol, find_symbols, language_for  # noqa: E402

TEST_PATTERNS = [
    re.compile(r"(^|/)(tests?|__tests__|spec|specs)/"),
    re.compile(r"(^|/)test_[^/]+\.py$"),
    re.compile(r"_test\.(py|go)$"),
    re.compile(r"\.(test|spec)\.[jt]sx?$"),
    re.compile(r"(Test|Tests)\.(java|php)$"),
]

IMPORT_PATTERN = re.compile(
    r"^\s*(import\s|from\s+\S+\s+import\s|use\s+[\w\\:]|#include\s|require(_once)?[\s(]|"
    r"(const|let|var)\s+.+=\s*require\()"
)
HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


@dataclass
class FileChange:
    path: str
    added: int = 0
    deleted: int = 0
    binary: bool = False
    untracked: bool = False
    hunk_lines: list[str] = field(default_factory=list)
    new_symbols: list[Symbol] = field(default_factory=list)
    removed_symbols: list[Symbol] = field(default_factory=list)
    imports: list[tuple[int, str]] = field(default_factory=list)

    @property
    def language(self) -> str:
        return language_for(self.path) or "other"

    @property
    def is_test(self) -> bool:
        return is_test_path(self.path)


@dataclass
class Limits:
    max_files: int = 25
    max_hunk_lines: int = 60
    max_lines: int = 400


def to_posix(path: str) -> str:
    return path.replace("\\", "/")


def is_test_path(path: str) -> bool:
    posix = to_posix(path)
    return any(p.search(posix) for p in TEST_PATTERNS)


def git(args: list[str], cwd: Path) -> str:
    result = subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def in_git_repo(cwd: Path) -> bool:
    try:
        return git(["rev-parse", "--is-inside-work-tree"], cwd).strip() == "true"
    except (RuntimeError, OSError):
        return False


def has_head(cwd: Path) -> bool:
    try:
        git(["rev-parse", "--verify", "HEAD"], cwd)
        return True
    except RuntimeError:
        return False


def resolve_range(args: argparse.Namespace, cwd: Path) -> tuple[list[str], str, bool]:
    """Return the git diff arguments, a label, and whether to include untracked files."""
    if args.staged:
        return ["--cached"], "staged changes", False
    if args.since:
        base = git(["merge-base", args.since, "HEAD"], cwd).strip()
        return [base], f"changes since {args.since} (merge-base {base[:8]}, includes uncommitted)", True
    if args.commits:
        if ".." not in args.commits:
            raise RuntimeError("--commits expects A..B")
        start, end = args.commits.replace("...", "..").split("..", 1)
        return [start, end or "HEAD"], f"commits {args.commits}", False
    if has_head(cwd):
        return ["HEAD"], "uncommitted changes (staged + unstaged vs HEAD)", True
    return ["--cached"], "staged changes (repository has no commits yet)", True


def parse_hunks(change: FileChange, diff_text: str) -> None:
    new_line = 0
    old_line = 0
    lang = language_for(change.path)
    in_hunk = False
    for raw in diff_text.splitlines():
        header = HUNK_HEADER.match(raw)
        if header:
            in_hunk = True
            new_line = int(header.group(1))
            old_match = re.match(r"^@@ -(\d+)", raw)
            old_line = int(old_match.group(1)) if old_match else 0
            change.hunk_lines.append(raw)
            continue
        if not in_hunk:
            continue
        change.hunk_lines.append(raw)
        if raw.startswith("+"):
            note_added(change, raw[1:], new_line, lang)
            new_line += 1
        elif raw.startswith("-"):
            if lang:
                change.removed_symbols.extend(find_symbols([raw[1:]], lang, old_line))
            old_line += 1
        elif raw.startswith("\\"):
            continue
        else:
            new_line += 1
            old_line += 1


def note_added(change: FileChange, text: str, line: int, lang: str | None) -> None:
    if lang:
        change.new_symbols.extend(find_symbols([text], lang, line))
    if IMPORT_PATTERN.match(text):
        change.imports.append((line, text.strip()))


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return b"\0" in handle.read(8000)
    except OSError:
        return True


def untracked_change(cwd: Path, rel: str) -> FileChange:
    change = FileChange(path=to_posix(rel), untracked=True)
    full = cwd / rel
    if is_binary_file(full):
        change.binary = True
        return change
    lines = full.read_text(encoding="utf-8", errors="replace").splitlines()
    change.added = len(lines)
    change.hunk_lines.append(f"@@ -0,0 +1,{len(lines)} @@ (new untracked file)")
    lang = language_for(rel)
    for number, text in enumerate(lines, start=1):
        change.hunk_lines.append("+" + text)
        note_added(change, text, number, lang)
    return change


def collect_git(cwd: Path, diff_args: list[str], untracked: bool, files: list[str]) -> list[FileChange]:
    base = ["diff", "--no-color", "--no-ext-diff", "--no-renames", *diff_args]
    pathspec = ["--", *files] if files else []
    changes: list[FileChange] = []
    for row in git([*base, "--numstat", *pathspec], cwd).splitlines():
        parts = row.split("\t", 2)
        if len(parts) != 3:
            continue
        added, deleted, path = parts
        change = FileChange(path=to_posix(path))
        if added == "-" and deleted == "-":
            change.binary = True
        else:
            change.added, change.deleted = int(added), int(deleted)
        changes.append(change)
    if untracked:
        known = {c.path for c in changes}
        others = git(["ls-files", "--others", "--exclude-standard", *pathspec], cwd).splitlines()
        changes.extend(untracked_change(cwd, rel) for rel in others if to_posix(rel) not in known)
    changes.sort(key=lambda c: c.path)
    for change in changes:
        if not change.binary and not change.untracked:
            parse_hunks(change, git([*base, "-U3", "--", change.path], cwd))
    return changes


def collect_plain(cwd: Path, files: list[str], limits: Limits) -> list[FileChange]:
    paths: list[str] = []
    if files:
        paths = [to_posix(f) for f in files]
    else:
        for root, dirs, names in os.walk(cwd):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(names):
                paths.append(to_posix(os.path.relpath(Path(root) / name, cwd)))
                if len(paths) > limits.max_files * 4:
                    break
    changes: list[FileChange] = []
    for rel in paths:
        full = cwd / rel
        if not full.is_file():
            continue
        change = FileChange(path=rel)
        if is_binary_file(full):
            change.binary = True
        else:
            lines = full.read_text(encoding="utf-8", errors="replace").splitlines()
            change.added = len(lines)
            lang = language_for(rel)
            if lang:
                change.new_symbols = find_symbols(lines, lang)
        changes.append(change)
    return changes


def render(changes: list[FileChange], label: str, limits: Limits, note: str = "") -> str:
    trimmed: list[str] = []
    skipped_binary = [c.path for c in changes if c.binary]
    text_changes = [c for c in changes if not c.binary]
    if len(text_changes) > limits.max_files:
        dropped = text_changes[limits.max_files :]
        trimmed.append(
            f"{len(dropped)} files not shown (max {limits.max_files}): "
            + ", ".join(c.path for c in dropped[:10])
            + (" ..." if len(dropped) > 10 else "")
        )
        text_changes = text_changes[: limits.max_files]

    out: list[str] = [f"# Change scope: {label}", ""]
    if note:
        out += [f"> Note: {note}", ""]
    if not changes:
        out.append("No changes found.")
        return "\n".join(out) + "\n"

    out += ["| File | + | - | Language | Test? |", "|---|---|---|---|---|"]
    for c in text_changes:
        flag = "new" if c.untracked else ""
        out.append(
            f"| {c.path}{' (' + flag + ')' if flag else ''} | {c.added} | {c.deleted} "
            f"| {c.language} | {'yes' if c.is_test else 'no'} |"
        )
    tests = sum(1 for c in text_changes if c.is_test)
    out += [
        "",
        f"Totals: {len(text_changes)} files, +{sum(c.added for c in text_changes)} "
        f"/ -{sum(c.deleted for c in text_changes)}, tests touched: {tests}.",
        "",
    ]
    if skipped_binary:
        out += [f"Binary files skipped: {', '.join(skipped_binary)}", ""]

    out.append("## New or changed symbols")
    sym_rows = [f"- `{c.path}:{s.line}` {s.kind} `{s.name}`" for c in text_changes for s in c.new_symbols]
    out += (sym_rows or ["- none found"]) + [""]
    removed = [f"- `{c.path}:{s.line}` {s.kind} `{s.name}`" for c in text_changes for s in c.removed_symbols]
    if removed:
        out += ["## Removed or rewritten symbols", *removed, ""]
    out.append("## New imports")
    imp_rows = [f"- `{c.path}:{line}` `{text}`" for c in text_changes for line, text in c.imports]
    out += (imp_rows or ["- none found"]) + [""]

    reserve = 6
    if len(out) + reserve > limits.max_lines:
        trimmed.append(f"summary cut to {limits.max_lines} lines; hunks not shown")
        out = out[: limits.max_lines - reserve]
    else:
        out.append("## Hunks")
        for c in text_changes:
            if not c.hunk_lines:
                continue
            hunk = c.hunk_lines[: limits.max_hunk_lines]
            if len(c.hunk_lines) > limits.max_hunk_lines:
                trimmed.append(f"{c.path}: hunks cut from {len(c.hunk_lines)} to {limits.max_hunk_lines} lines")
            block = ["", f"### {c.path}", "```diff", *hunk, "```"]
            if len(out) + len(block) + reserve > limits.max_lines:
                trimmed.append(f"{c.path}: hunks not shown (total budget {limits.max_lines} lines reached)")
                continue
            out += block
        out.append("")

    out.append("## Trimmed")
    out += [f"- {t}" for t in trimmed] or ["- nothing"]
    return "\n".join(out) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarise a code change for explanation.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--staged", action="store_true", help="only staged changes")
    group.add_argument("--since", metavar="REF", help="changes since the merge-base with REF")
    group.add_argument("--commits", metavar="A..B", help="changes in a commit range")
    parser.add_argument("--files", nargs="+", default=[], help="limit to these paths")
    parser.add_argument("--cwd", default=".", help="repository or folder to inspect")
    parser.add_argument("--max-files", type=int, default=Limits.max_files)
    parser.add_argument("--max-hunk-lines", type=int, default=Limits.max_hunk_lines)
    parser.add_argument("--max-lines", type=int, default=Limits.max_lines)
    return parser


def run(argv: list[str]) -> str:
    args = build_parser().parse_args(argv)
    cwd = Path(args.cwd).resolve()
    limits = Limits(args.max_files, args.max_hunk_lines, args.max_lines)
    if not in_git_repo(cwd):
        changes = collect_plain(cwd, args.files, limits)
        note = "not a git repository, so there is no diff; listing files and their symbols instead."
        return render(changes, f"files in {cwd.name}", limits, note)
    diff_args, label, untracked = resolve_range(args, cwd)
    return render(collect_git(cwd, diff_args, untracked, args.files), label, limits)


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.stdout.write(run(argv))
    except RuntimeError as exc:
        print(f"scope.py: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
