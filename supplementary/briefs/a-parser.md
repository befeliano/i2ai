# a-parser — member A (M79), Opus 5.5 medium
Writes: supplementary/module/parser* (and package files it needs), supplementary/contracts/,
supplementary/handoffs/a-parser.md.
Task: read the live page (link given at run time) into a data model and publish its schema as a contract.
Start from supplementary/analysis/page_analysis.md (what is on the page and the pitfalls).
Ask M79 before deciding (options with trade-offs):
1. Parsing approach: an HTML parser over data-* attributes vs. regular expressions vs. both with a cross-check.
2. Model shape: course -> section -> meetings (P1/P2 under one section) — and how `*` codes are handled.
3. What to keep per curriculum (2021/2024): type, group, semester, credit, ECTS, T+U.
4. How to normalise Turkish text (I/İ, combining dot) and HTML entities.
Done when: the contract file exists with a version, and the parser prints the counts from page_analysis.md
(78 meetings, 56 codes) from the live page, shown as command + output in the handoff.
