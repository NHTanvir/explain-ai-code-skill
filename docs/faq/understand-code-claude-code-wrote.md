# How do I understand code that Claude Code wrote for me?

Run the skill before you commit:

```text
/explain-ai-code
```

It reads your uncommitted changes (staged, unstaged and new files) with `scripts/scope.py`, which lists the changed files, the new or changed functions and classes with `file:line`, new imports and whether tests were touched. The agent then turns the diff into at most seven decisions, such as "uses a dict cache instead of `functools.lru_cache`", and walks each one: what the code does, why that choice is likely, what the alternative would cost and which line to read.

Reasons are always marked "likely". The agent did not see a design document, so it does not present guesses as facts.

At the end you get `docs/explain/<date>-<slug>.md` with the decisions, trade-offs, risky lines, open questions and three Q&A pairs.

If you only want part of the change, scope it:

```text
/explain-ai-code --files src/auth.py src/session.py
/explain-ai-code --staged
```
