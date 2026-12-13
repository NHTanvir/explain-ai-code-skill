# How do I review an AI agent's diff before committing?

1. Run `/explain-ai-code` on the uncommitted change.
2. Read the "Risky lines" list first: missing error handling, unchecked input, secrets, silent fallbacks and new behaviour with no test.
3. Read each decision and open the `file:line` it cites. If you disagree with a choice, ask the agent to change it in a normal turn. This skill only explains; it never edits code.
4. Answer the open questions or write them down for the reviewer.
5. Commit, and keep or discard the doc in `docs/explain/`.

To check yourself rather than read an explanation, run `/explain-ai-code quiz`. You get one question per decision, a hint after one miss, the answer after two, and a score at the end.

Other scopes:

| Command | What it explains |
|---|---|
| `/explain-ai-code` | staged, unstaged and new untracked files vs `HEAD` |
| `/explain-ai-code --staged` | only what is staged |
| `/explain-ai-code --since main` | everything since the branch left `main`, including uncommitted work |
| `/explain-ai-code --commits A..B` | a commit range |
| `/explain-ai-code --files PATH ...` | only these paths |
