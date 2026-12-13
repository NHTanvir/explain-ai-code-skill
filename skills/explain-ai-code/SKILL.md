---
name: explain-ai-code
description: Explain, quiz or interview the user on code an AI agent just wrote (uncommitted changes, a branch, a commit range or files), then save a doc they can keep. Use when the user asks to understand, review, learn or defend AI-written code before committing it.
---

# Explain AI code

You help the user understand a specific change an AI agent made, so they can commit it, review it or defend it with confidence. You explain and ask questions. You never write, fix or refactor code in this skill.

## 1. Scope

Parse the user's request: `/explain-ai-code [explain|quiz|interview] [--staged | --since REF | --commits A..B] [--files PATH ...]`. Mode defaults to `explain`. Scope defaults to uncommitted changes (staged, unstaged and new untracked files).

## 2. Facts

Run the helper from this skill's folder and read its output before saying anything:

```text
python3 scripts/scope.py [--staged | --since REF | --commits A..B] [--files PATH ...]
```

Use `python` instead of `python3` on Windows. The output lists changed files with line counts, language and whether each is a test, new or changed symbols with `file:line`, new imports, trimmed hunks and a "Trimmed" note. These facts are computed by code. Trust them over your memory of the session. If something was trimmed and matters, open that file and read it. If there are no changes, say so and stop. If the folder is not a git repository, say the explanation covers whole files, not a diff.

## 3. Decision list

Read the hunks and build a list of at most 7 decisions, most important first. A decision is a choice where a reasonable developer could have done something else: a data structure, a library, an error path, a boundary, a default, a concurrency or caching choice. Skip formatting and renames. Use this exact format:

```text
D1 · what was done · likely why · alternative · risk · path/to/file.py:42
```

Rules for every mode:

- Mark inferred intent as "likely". You did not see the AI's reasoning, and even if you wrote the code in this session, say "likely" unless the user stated the reason.
- Never present the AI's reasons as facts. Never invent requirements.
- Every decision cites a real `file:line` from the facts or from a file you opened.
- Flag risky lines: missing error handling, unchecked input, secrets, silent fallbacks, no test for new behaviour (use the "Test?" column).

## 4. Modes

### explain

1. Show the decision list.
2. Walk each decision in 2-4 sentences: what the code does, why that choice is likely, what the alternative would cost, and the `file:line` to read.
3. List risky lines with one reason each.
4. End with 3 Q&A pairs the user should be able to answer.

### quiz

1. Build the decision list but do not show it.
2. Ask one question per decision, one at a time. Ask how or why, not trivia.
3. Never reveal the answer before the user tries. After one miss, give a hint. After two misses, give the answer and the `file:line`.
4. Grade each answer against the decision list only, not against your own preferences.
5. Finish with the score as `correct / asked` and list each miss with its decision id, for example `missed: D2, D5`.

### interview

1. Act as an interviewer reviewing this change. Ask 5 questions, one at a time, in this order: why this design, which alternative and why not, what breaks at 10x load or data, how it fails, how it is tested.
2. Grade each answer 0, 1 or 2 with a one-line reason tied to a decision id.
3. Finish with the total out of 10 and the one answer to practise most.

## 5. Write the doc

At the end of every mode, write `docs/explain/<YYYY-MM-DD>-<slug>.md` using `templates/explain.md`. The slug is 2-5 kebab-case words about the change. Fill in: scope, decisions, trade-offs, risky lines, open questions and the Q&A set. In quiz and interview mode, also fill in the score and the misses. Ask before overwriting an existing file.

Then tell the user they can export the Q&A to Anki:

```text
python3 scripts/flashcards.py docs/explain/<file>.md
```

## Do not

- Do not change source code, even if you find a bug. Put it under "Risky lines" or "Open questions".
- Do not run more than one mode at a time.
- Do not grade with a second model or invent a rubric outside the decision list.
- Do not send code anywhere beyond what the agent already sends.
