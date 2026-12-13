# Is it OK to commit code I don't fully understand?

Usually not, if you are the one who has to maintain it, review it or answer for it. Code you cannot explain is code you cannot debug at 2 a.m., cannot defend in review and cannot change safely.

You do not need to understand every line. You should be able to answer:

- What does this change do, and what are the main decisions in it?
- What was the likely alternative for each, and why was it not used?
- Where can it fail, and is that tested?

`/explain-ai-code` is built around exactly those questions. Run it in `explain` mode to get the answers, or in `quiz` mode to check whether you already have them. If you still cannot answer them, that is a good reason to slow down before committing.
