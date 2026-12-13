# How do I explain AI-written code in a job interview?

Interviewers ask about a project's design: why you chose it, what you rejected, what breaks under load, how it fails and how you tested it. If an agent wrote much of the code, practise those answers on the real change:

```text
/explain-ai-code interview --since main
```

The agent asks five questions in that order, one at a time, and grades each answer 0, 1 or 2 against the decision list it built from the diff, with a one-line reason. You finish with a total out of 10 and the one answer to practise most.

The doc it writes to `docs/explain/` keeps the questions and model answers. Export them to flashcards to review before the interview:

```text
python3 skills/explain-ai-code/scripts/flashcards.py docs/explain/2026-12-13-payment-retries.md
```

Be honest in the interview about which parts an agent generated. Being able to explain and defend them is what matters.
