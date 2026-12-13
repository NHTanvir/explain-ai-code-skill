# explain-ai-code-skill vs rederive

[rederive](https://github.com/EricJujianZou/rederive) is a Socratic skill that asks how you would build each part of a repository, so you re-derive its design decisions yourself. A background agent maps the system into 5 to 10 problems in `.rederive/map.md` and logs your struggles in `.rederive/log.md`.

Both projects aim at the same worry: code an AI wrote that you cannot explain. They work at different sizes.

| | explain-ai-code-skill | rederive |
|---|---|---|
| Scope | One change: uncommitted, staged, `--since REF`, `--commits A..B` or `--files` | The whole repository, mapped into 5 to 10 problems |
| Modes | `explain`, `quiz`, `interview` | Questions only; its README says it won't explain things |
| Output you keep | `docs/explain/<date>-<slug>.md`, plus an Anki CSV | Notes in a git-excluded `.rederive/log.md` |
| Requirements | `git` and Python 3.11+ (stdlib only); no shell scripts | `git`, `bash` and `python3` |
| Windows | Helper calls `git` with argument lists; CI runs on Windows | Needs bash |
| Facts | Changed files, symbols, imports and tests computed by `scope.py` | Background agent builds the map |

## When rederive is the better choice

If you want to deeply learn a whole codebase from first principles, rederive is built for that and this skill is not. Its long, question-only sessions make you rebuild the reasoning yourself, which is slower but sticks. This skill deliberately has no whole-repo curriculum.

## When this skill is the better choice

When you need to understand, review or defend one specific AI-written change today: before a commit, before a review, or before an interview where you will be asked about it.
