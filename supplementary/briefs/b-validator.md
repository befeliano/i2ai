# b-validator — member B (M40), Opus 5.5 medium
Writes: supplementary/validator/, supplementary/handoffs/b-validator.md.
Must NOT read supplementary/module/solver* (independence is the point). May read the parser contract.
Task: a checker that takes a selection (codes + sections) and a student input, re-reads the live page and
says valid / invalid with reasons.
Ask M40 which checks count (options): section exists on the page; no two meetings overlap (minute level);
P1+P2 of a split section both present; one section per course; retake placed; unavailable hours avoided;
unwanted courses/instructors absent; load cap; equivalent courses not doubled (Turkish II vs special).
Until the contract exists, draft against page_analysis.md and keep the reading layer small and replaceable.
Done when: it rejects hand-made invalid selections and accepts a valid one (evidence in handoff).
