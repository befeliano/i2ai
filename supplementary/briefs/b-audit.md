# b-audit — member B (M40), Opus 5.5 medium, read-only
Writes: supplementary/handoffs/b-audit.md only (scratch files in supplementary/data/raw/, git-ignored).
Task: be the independent second reader of the page, for REPORT.md "Data" and "Checks".
1. Re-derive the facts in supplementary/analysis/page_analysis.md from the live page with your own method;
   list every disagreement.
2. When a-parser's output exists, compare it card by card with your reading; report mismatches with evidence.
3. List what the page does not say but the module needs (e.g. load cap, elective counts), as questions
   with options for M40.
Never edit code. Done when: counts match or each mismatch is explained, with commands and outputs.

## Update from chief-b (13:51)
- Parser exists: from supplementary/: `python -m module.parser <URL> --out <git-ignored file>`. Do task 2 now:
  compare card by card with your own reading (contract v1.1, ids `*@1`, `*@3`).

## Update from chief-b (13:55)
- Run the parser (venv: ..\.venv\Scripts\python -m module.parser <URL> --out data/raw/parsed.json from
  supplementary/) and do task 2 now. Report mismatches with evidence; chief-b forwards them to chief-a.
