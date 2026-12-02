# b-validator handoff — 2026-12-02 19:50 (Part 2 step 2, after the class)
Status: done
Session note: this is a FRESH session that reconstructs the b-validator role (the original session could not be
resumed). It read AGENTS.md, briefs/_common.md, briefs/b-validator.md, the previous handoff (kept below in short),
agent-reports/in-class/pair10_teamCluster_claude-code-3.md (not edited), tr/devir-raporu-M79.md, handoffs/a-solver.md,
handoffs/review.md "Part 2 baseline review", module/baseline.py and REPORT.md. No git command was run by me
(make_zip.py itself calls `git ls-files`, read-only). Write permission for this task came from the lead (chief-b):
REPORT.md, tools/make_zip.py (SECTIONS only), this file. TESTS.md not touched (b-tests).

Done:
- REPORT.md `## Checks`: 3 new bullets at the end: what the two baselines are (both decided by M79, baseline.py),
  scored with our lexicographic objective and judged by the validator; the gain over each; when there is no gain
  and why; pointer to TESTS.md and the command.
- REPORT.md `## After the class` (new, just before `## Other topics`): what was added (M79: baseline.py with a-solver
  + reviewer, from 18:57; M40: TESTS Baseline/Scores lines, Checks, this section, DECISIONS lines, with b-tests,
  b-validator, b-audit and a lead session; about 2 h each, members' statement), why not in the lab (part 2
  requirement given at the end of class; step 1 froze development), what changed (no module behaviour).
- REPORT.md `## AI use` table: 2 rows (a-solver + reviewer (A), after; lead + b-tests/-validator/-audit (B), after).
- supplementary/tools/make_zip.py: SECTIONS now has 14 entries, "After the class" before "Other topics".

Claim: the Checks text matches the live output; REPORT.md is 231/250 lines, 0 lines > 120 chars, 14 headings in order;
make_zip pre-checks all ok.

Evidence 1 (from supplementary/, live page): `PYTHONUTF8=1 ../.venv/Scripts/python -m module.baseline --all
  tests_students --compact` -> exit 0. Order T1..T6, T7_nogpa, T7, T8. Assignment baseline: "equal on every key" in
  T1, T2, T4, T6, T7_nogpa, T7, T8; "ours better on gaps" T3 (gaps 1.0 vs 2.0), T5 (5.0 vs 9.0).
  Required baseline: ours better on ects T1/T5/T8 (27 ECTS vs 29/28/29; cap drops 152114023), on gaps T2 (7.0 vs
  2.0), T4 (4.0 vs 1.0), T7_nogpa (7.0 vs 2.0), on placed T7 (30 vs 33 ECTS; 152114023 clashes), on wanted T6
  (empty); T3 "baseline better on placed, but baseline INVALID (unavailable_avoided)", T5 "ours better on ects,
  but baseline INVALID (unwanted_absent)".
Evidence 2 (full form, same command without --compact, saved to $TEMP/bl_full.txt): "Baseline valid: yes" x9;
  "Required baseline valid: no" for T3 (152116028-A Fri 14:00-16:00 in unavailable Fri 09:00-18:00) and T5
  (unwanted instructor teaches 152114012-A), yes for the other 7.
Evidence 3 (repo root): `PYTHONUTF8=1 .venv/Scripts/python supplementary/tools/make_zip.py --dry-run` -> exit 0:
  REPORT 231/250, TESTS 111/150, DECISIONS 84/100, all lines <= 120, title ok,
  "ok REPORT.md: the 14 '## ' sections, exact names, in order", no images/tags/emails/private words,
  120 files (1 tracked excluded), "all checks ok; dry run, zip not built".
Evidence 4: `wc -l REPORT.md` -> 231; `awk 'length>120' REPORT.md` -> nothing; check_limits.sh -> 3 x ok.

Notes for the lead (not fixed: outside my write permission):
1. make_zip.py docstring line 11 still says "exactly the 13 sections"; AGENTS.md also lists 13 sections.
2. pair10_teamCluster.zip in the repo root is dated 16:09:49 (Part 1 build), not from this run; M79 rebuilds
   the final one with --build.
3. REPORT `## Project structure` / `## Functions` do not list module/baseline.py yet (1-2 lines would do).
4. The required baseline in T7 is "T7 (gpa 3.2)"; the REPORT says "T7 both cap runs" for the 2 T7 runs from
   --all (T7 and T7_nogpa); T7b/T7d objective orders were not baseline-run here.

Open questions for the member: none.
Decisions taken: none new (both baselines were decided by M79; DECISIONS lines are the lead's job).

Earlier work of this role (before the class ended, unchanged): validator (page_reader, checks, validate,
selftest), validate_selection() API, make_zip.py packager, drill fixes B1/B2. See the in-class report.
Next: on request, review another worker's output, then the end-of-work report.

## Fixes after the lead's message (19:5x)
- make_zip.py docstring line 11: "exactly the 14 sections". AGENTS.md (lead-authorised, this edit only): line 15
  "the 14 `##` sections"; section list now "... Checks · Sources · After the class · Other topics."
- REPORT.md: Project structure +1 line (module/baseline.py); Functions +2 rows (baseline.baseline /
  baseline_required; baseline.score / compare and `-m module.baseline`).
Evidence: `wc -l REPORT.md` -> 234; `awk 'length>120' REPORT.md AGENTS.md` -> nothing; make_zip --dry-run ->
  "ok REPORT.md: 234/250 lines", "ok ... the 14 '## ' sections, exact names, in order", "all checks ok".

## Review of b-audit (part 2) — DECISIONS.md lines 74-84, read-only
Checked: 5 fields per line (split on " | ": 5 x 11); 84/100 lines, max line 120 (lines 77, 78, 80, 81 are exactly
120); no names (only M79/M40); times plausible (74 = 18:57 start in tr/devir-raporu-M79.md 2b; 75-79 19:07 within
a-solver's "19:0x"; 80-84 19:45, baseline.py last changed 19:39); 80-82 meet the PDF rule (how much time + why);
contents agree with REPORT (2 h each, 18:57, step 1 froze development, b-tests/b-validator/b-audit + lead).
Findings (replacements keep every line <= 120 chars):
1. MAJOR line 74: section should be the new REPORT section ->
   `2026-12-02 18:57 | After the class | after-class work split | sequential, not parallel: M79 first, then M40 | M79`
2. MAJOR line 80 (also shortened, "After the class" is 3 chars longer) ->
   `2026-12-02 19:45 | After the class | extra time taken | M79 about 2 hours, M40 about 2 hours | members' statement`
3. MAJOR line 81 ->
   `2026-12-02 19:45 | After the class | why extra time (1) | baseline task given only in part 2 | step 1 froze code`
4. MAJOR line 82 ->
`2026-12-02 19:45 | After the class | why extra time (2) | update TESTS, REPORT, DECISIONS; final reports | part 2 text`
5. MINOR lines 77, 78: "stronger baseline" vs "required baseline" in REPORT Checks; same length, so swap the word:
   `... | Checks | required baseline (both kept) | ...` and `... | Checks | required baseline: load | ...`
   (or the lead keeps "stronger" and I change REPORT; one term in both files).
6. INFO lines 83, 84: "AI use" is right (REPORT has the after-class rows there); 84 (cross-review) is true once this
   review exists. Line 80 states M40's 2 hours at 19:45 while M40's work is still going on: fine as the members'
   statement, but re-check before the final commit.
Note: DECISIONS.md is "append-only" (AGENTS.md); changing lines 74, 80-82 edits recent lines of this session,
not history from class. If the lead prefers strict append-only, add one line instead, e.g.
`2026-12-02 19:5x | After the class | section of lines 74, 80-82 | read them as After the class | new REPORT section`.

## Fixes from b-tests' review (lead decision, ~20:0x)
- REPORT Checks: "9 of 11 runs (T1, T2, T4, T6, T7a-d, T8)"; assignment baseline "valid in all 11 runs";
  "T7c" for T7 no gpa; "more courses in T7a/b (33/32 vs 30 ECTS". Term "required baseline" kept.
- REPORT line 16 "32-case self-test"; line 172 "Self-test: 32 cases (24 hand-made, 3 function-level, 5 page reader)".
Evidence (from supplementary/): `-m module.baseline --profile tests_students/T7_profile.json --objective
  prefs,ects,compact` -> "equal on every key", "Baseline valid: yes", required ects 30 "ours better on placed";
  `--profile tests_students/T7_nogpa_profile.json --objective compact,ects,prefs` -> "equal on every key",
  "Baseline valid: yes" (required: "ours better on days", 3 vs 4; not added to REPORT).
  `validator/selftest.py` -> exit 0, 32 PASS lines, 0 FAIL, "0 failed"; 3 "fn:" + 5 "reader:/cli:" cases.
  REPORT 234/250, 0 lines > 120; make_zip --dry-run all ok (14 sections); check_limits.sh 3 x ok.
