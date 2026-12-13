# How do I turn my code into Anki flashcards?

Every run of `/explain-ai-code` writes a doc with a `## Q&A` section:

```markdown
## Q&A

Q: Why does the client retry three times?
A: Likely to cap total wait at about 3 seconds (D1, src/net.py:12).
```

Export it:

```text
python3 skills/explain-ai-code/scripts/flashcards.py docs/explain/2026-12-13-retry-logic.md
```

This writes `docs/explain/2026-12-13-retry-logic.csv` with three columns: front, back and tags. Commas, quotes and multi-line answers are quoted correctly. Use `-o` to pick the output path and `--tags` to set your own tags.

In Anki, choose File, then Import, pick the CSV, set the field separator to comma, and map the third column to Tags.

The script exits with an error if the doc has no `## Q&A` section or the section has no `Q:`/`A:` pairs. It needs only Python 3.11 or newer.
