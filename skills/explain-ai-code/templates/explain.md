# Explain: {{title}}

- Date: {{YYYY-MM-DD}}
- Scope: {{uncommitted changes | staged | since REF | commits A..B | files}}
- Mode: {{explain | quiz | interview}}
- Files: {{n}} changed, +{{added}} / -{{deleted}}, tests touched: {{tests}}

## Summary

{{Two or three sentences: what this change does and why it likely exists.}}

## Decisions

| Id | What | Likely why | Alternative | Risk | Where |
|---|---|---|---|---|---|
| D1 | {{what}} | {{likely why}} | {{alternative}} | {{risk}} | `{{path:line}}` |

## Trade-offs

- D1: {{what this choice gains and what it gives up}}

## Risky lines

- `{{path:line}}`: {{why it is risky}}

## Open questions

- {{Something the code does not answer that the author or reviewer should decide.}}

## Score

{{quiz: correct / asked, misses by decision id. interview: total / 10 with each grade. explain: leave as "n/a".}}

## Q&A

Q: {{question}}
A: {{answer, citing a decision id and path:line}}

Q: {{question}}
A: {{answer}}

Q: {{question}}
A: {{answer}}
