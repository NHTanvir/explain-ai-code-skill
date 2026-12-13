# explain-ai-code-skill: understand and explain the code your AI agent wrote

Before you commit AI-written code, get the decisions explained, get quizzed on them, and keep a doc you can defend in review or an interview.

```text
npx skills add NHTanvir/explain-ai-code-skill
/explain-ai-code                 # explain uncommitted changes
/explain-ai-code quiz --since main
```

`explain-ai-code-skill` is a Markdown agent skill with small, stdlib-only Python helpers. It works on the change your agent just made, not the whole repository, and it only explains. It never edits your code.

## What it does

1. **Scopes the change.** `scripts/scope.py` runs `git` directly (argument lists, no shell) and prints the facts: changed files with `+`/`-` counts, language and whether each is a test, new or changed functions and classes with `file:line`, new imports, and trimmed hunks. It tells you what it trimmed.
2. **Builds a decision list.** The agent turns the diff into at most seven decisions in one format:

   ```text
   D3 · caches tokens in a dict · likely to avoid a network call per request · functools.lru_cache · grows without bound · src/auth.py:42
   ```

   Intent is always marked "likely". The AI's reasons are never presented as facts.
3. **Runs one of three modes.**
   - `explain`: walks each decision with `file:line`, flags risky lines, ends with three Q&A pairs.
   - `quiz`: one question per decision, no answer before you try, a hint after one miss, the answer after two, and a score as `correct / asked` with misses linked to decision ids.
   - `interview`: five interviewer questions (why, alternative, scale, failure, testing), each graded 0 to 2 with a one-line reason.
4. **Writes a doc you keep.** `docs/explain/<YYYY-MM-DD>-<slug>.md` with decisions, trade-offs, risky lines, open questions, the score and a Q&A set.
5. **Exports flashcards.** `scripts/flashcards.py` turns the Q&A section into an Anki-importable CSV (front, back, tags).

## Install

With the skills CLI:

```text
npx skills add NHTanvir/explain-ai-code-skill
```

As a Claude Code plugin:

```text
/plugin marketplace add NHTanvir/explain-ai-code-skill
/plugin install explain-ai-code@explain-ai-code-skill
```

By hand: copy `skills/explain-ai-code/` into your agent's skills folder, for example `~/.claude/skills/explain-ai-code/` for Claude Code. Any agent that reads `SKILL.md` folders can use it.

Requirements: `git` and Python 3.11 or newer. No runtime dependencies. Works on Linux, macOS and Windows (use `python` instead of `python3` there).

## Usage

```text
/explain-ai-code [explain|quiz|interview] [--staged | --since REF | --commits A..B] [--files PATH ...]
```

| Scope | What it covers |
|---|---|
| default | staged, unstaged and new untracked files vs `HEAD` |
| `--staged` | only what is staged |
| `--since main` | everything since the merge-base with `main`, including uncommitted work |
| `--commits A..B` | a commit range |
| `--files PATH ...` | limit any scope to these paths |

Outside a git repository, `scope.py` lists files and their symbols instead and says there is no diff.

The helpers also run on their own:

```text
python3 skills/explain-ai-code/scripts/scope.py --since main --max-files 25 --max-hunk-lines 60 --max-lines 400
python3 skills/explain-ai-code/scripts/symbols.py src/app.py
python3 skills/explain-ai-code/scripts/flashcards.py docs/explain/2026-12-13-retry-logic.md
```

`symbols.py` uses regexes for Python, JavaScript, TypeScript, Go, Rust, Java and PHP. It finds functions, classes, types and exported constants. It is not a parser, so unusual formatting can be missed.

## Compared with rederive

[rederive](https://github.com/EricJujianZou/rederive) is a Socratic skill that maps a whole repository into 5 to 10 problems and asks how you would build each one. Its README says it won't explain things, and it needs `bash`.

| | explain-ai-code-skill | rederive |
|---|---|---|
| Scope | One change (diff, branch, commit range, files) | Whole repository |
| Modes | explain, quiz, interview | Questions only |
| Kept output | `docs/explain/*.md` and an Anki CSV | Git-excluded `.rederive/log.md` |
| Needs | `git`, Python 3.11+ | `git`, `bash`, `python3` |

Use this skill when you need to understand, review or defend a specific AI-written change today. Use rederive when you want a long, question-only session that rebuilds a whole codebase's design from first principles; it is the better tool for that. More detail in [docs/vs-rederive.md](docs/vs-rederive.md).

## FAQ

- [How do I understand code that Claude Code wrote for me?](docs/faq/understand-code-claude-code-wrote.md)
- [How do I explain AI-written code in a job interview?](docs/faq/explain-ai-code-in-interview.md)
- [How do I review an AI agent's diff before committing?](docs/faq/review-ai-agent-diff-before-committing.md)
- [How do I turn my code into Anki flashcards?](docs/faq/turn-code-into-anki-flashcards.md)
- [Is it OK to commit code I don't fully understand?](docs/faq/commit-code-you-dont-understand.md)

## Status

v0.1. The helpers have unit tests that run on Linux, macOS and Windows in CI. The quality of the explanations depends on the model you run the skill with; no model evaluation has been run yet.

## Privacy

No telemetry. The helpers read your repository locally. Nothing leaves your machine except what your agent already sends to its model.

## Development

```text
uv sync --locked
uv run ruff check .
uv run mypy
uv run pytest
npm ci && npm run lint:md
```

## License

MIT
