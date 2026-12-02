# b-tests handoff — 2026-12-02 ~14:15 (step 4: TESTS.md assembled, T6 and T7 fixed)
Status: done
Done: TESTS.md written by b-tests on M40's request (T1-T7, 69/150 lines). Profiles in
  supplementary/tests_students/: T1..T7_profile.json + T7_nogpa_profile.json. The per-student T?.md
  drafts were removed (their text now lives only in TESTS.md). Run outputs (git-ignored):
  supplementary/data/raw/test_runs/<run>_sel.json and <run>_val.json.
Fixes (from mailbox/from-a.md 14:05 and DECISIONS 14:06):
  T6: profile now lists only want 503001501 + extra 503002505, 503002506 (was 7 extras, all 8 placed).
  T7: T7_profile.json is again an exact copy of examples/profile_objective_demo.json (gpa 3.2);
      T7_nogpa_profile.json = same with gpa null; four runs a-d as in REPORT "When the objective changes".
Claim: on the current solver (load cap, T+U for missing ECTS, Q9, Q12) every run is VALID by the
  independent validator, and the T7 numbers equal the REPORT.md table (33/32/30/28 ECTS).
Evidence (from supplementary/, repo .venv, live page):
  ../.venv/Scripts/python -W ignore -m module.cli --profile tests_students/<P> --json --out <run>_sel.json [--objective O]
  ../.venv/Scripts/python -W ignore validator/validate.py --profile tests_students/<P> --selection <run>_sel.json
    T1 module=0 validator=0 | 29 ECTS, 4 d, 5 h; not placed 152114021 (cap)
    T2 module=0 validator=0 | 30 ECTS, 4 d, 2 h; not placed 152114023 (clash), 151014212 (cap)
    T3 module=0 validator=0 | 26 ECTS, 4 d, 1 h; not placed 152116028 (Friday)
    T4 module=0 validator=0 | 23 ECTS, 2 d, 1 h
    T5 module=0 validator=0 | 28 ECTS, 4 d, 5 h; not placed 152114012 (avoided instructor, rotation)
    T6 module=0 validator=0 | load 9 (3 class h each), 2 d, 0 h
    T7a gpa 3.2 ects,prefs,compact  module=0 validator=0 | 33 ECTS, wanted 0, 4 d, 5 h
    T7b gpa 3.2 prefs,ects,compact  module=0 validator=0 | 32 ECTS, wanted 1, 4 d, 5 h
    T7c no gpa ects,prefs,compact   module=0 validator=0 | 30 ECTS, wanted 1, 4 d, 2 h
    T7d no gpa compact,ects,prefs   module=0 validator=0 | 28 ECTS, wanted 0, 3 d, 5 h
  bash supplementary/tools/check_limits.sh -> ok TESTS.md: 69/150 lines (REPORT 169/250, DECISIONS 50/100);
  awk 'length>120' TESTS.md -> no output.

For REPORT.md ("When the objective changes"): the existing table (REPORT.md lines 100-112) matches runs
  T7a-T7d exactly; no change needed. TESTS.md T7 cites the same four runs.
Remaining notes for M79 (minor, not blocking): T6 score shows "placed": 0 with 3 courses selected;
  module.parser prints a DeprecationWarning (datetime.utcnow) on Python 3.12.

## Step 5 (~14:25): one-command re-check
Done: supplementary/tests_students/run_all.py + expected.json (built from the saved runs that TESTS.md cites,
  not from a new run). Runs the 10 runs in parallel (module, then validator, both live) and prints
  PASS / DRIFT (valid but selection or ECTS changed) / INVALID (validator invalid or a tool failed).
  --update rewrites expected.json; use it only after the member has reviewed the DRIFT lines.
Evidence (from supplementary/):
  ../.venv/Scripts/python tests_students/run_all.py  -> "10 PASS, 0 DRIFT, 0 INVALID of 10", exit 0, 12.3 s
  T1 expected tampered (999-X, ects 31) -> "DRIFT T1 ... ects 31 -> 29; removed ['999-X']; added
    ['151014212-A']", "9 PASS, 1 DRIFT", exit 1 (expected.json restored afterwards)
  --url .../no-such-page.html -> every run "INVALID ... module exit 3 ... 404", "10 INVALID of 10", exit 1

Open questions for the member: none.
Decisions taken: 14:06 (DECISIONS) T7 demo = gpa 3.2 (ects vs prefs) + no gpa (compact-first); M40 asked
  b-tests to assemble TESTS.md and fix T6, T7 (this step).
Next: rerun the 10 commands if the solver or the page changes before the deadline.

## Round 3b (chief-b subagent)
Status: done
Done:
- tests_students/run_all.py: children run with env PYTHONUTF8=1, PYTHONIOENCODING=utf-8 and "-X utf8";
  subprocess.run uses encoding="utf-8", errors="replace" (fixes the UnicodeDecodeError 0xdc traceback in the
  reader thread on Windows). Run T8 added to RUNS.
- tests_students/T8_profile.json: year 2, curriculum 2024, gpa null, retakes ["151012209"].
- tests_students/expected.json: T8 entry added (by hand, not --update).
- TESTS.md: "## T8: ..." block appended (78/150 lines).
Claim: the twin rule holds: retake 151012209-F placed, special section 151014212 not taken (same group).
Evidence:
  cd supplementary
  ..\.venv\Scripts\python -W ignore -X utf8 -m module.cli --profile tests_students/T8_profile.json --json --out data/raw/T8_sel.json
    selection 151012209-F 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114023-A 152114024-A
    score ects 29, cap 30, days 4, gaps 2.0; not_placed 152114021 (load cap)
    notes ["151014212: equivalent to a retake (same group in curriculum 2024), not taken twice"]
  cd validator; ..\..\.venv\Scripts\python -W ignore -X utf8 validate.py --profile ../tests_students/T8_profile.json --selection ../data/raw/T8_sel.json
    {"valid": true, "violations": [], notes: "ECTS total 29, cap 30 (gpa=None)"}  exit 0
  ..\.venv\Scripts\python -W ignore -X utf8 -m tests_students.run_all
    PASS T1 29 | T2 30 | T3 26 | T4 23 | T5 28 | T6 9 | T7a 33 | T7b 32 | T7c 30 | T7d 28 | T8 29 (all valid=True)
    11 PASS, 0 DRIFT, 0 INVALID of 11   exit 0, no traceback
  sh supplementary/tools/check_limits.sh (repo root)
    ok REPORT.md: 193/250 lines / ok TESTS.md: 78/150 lines / ok DECISIONS.md: 56/100 lines
Hand check: T1 took 151014212-A; T8 swaps it for the retake 151012209-F (both 2 ECTS), so ECTS stays 29;
  no selection contains both codes of the group.

## Part 2 step 2 (after class): Baseline + Scores in TESTS.md
Note: written by a fresh b-tests session, spawned by chief-b; the original b-tests session could not be resumed.
  Context rebuilt from AGENTS.md, briefs, this handoff, the in-class report, tr/devir-raporu-M79.md and
  handoffs/review.md ("Part 2 baseline review").
Status: done
Done: TESTS.md: in every block T1..T8, `Baseline:` and `Scores:` lines inserted right after the Selection lines
  (11-column labels, 11-space continuation). T7: all four runs a-d (one Baseline and one Scores entry each).
  The required baseline (M79's stronger one) is one short sentence at the end of each Scores entry.
  No other line changed. 78 -> 111/150 lines.
Claim: for all 11 runs (T1-T6, T7a-d, T8) the module's "ours" selection equals the TESTS.md Selection line
  (no mismatch). The assignment baseline equals ours in 9 runs; ours wins on gaps in T3 (1.0 vs 2.0) and
  T5 (5.0 vs 9.0). Required baseline: ours better in every run; it is INVALID in T3 (Friday) and T5 (avoided
  instructor).
Evidence (from supplementary/, live page):
  PYTHONUTF8=1 ../.venv/Scripts/python -W ignore -m module.baseline --all tests_students [--compact]
    9 blocks (T1..T6, T7_nogpa = T7c, T7 = T7a, T8); Selection lines = TESTS.md; Scores e.g.
    T3 "ours (ects 26, prefs 0, days 4, gaps 1.0) vs baseline (... gaps 2.0); ours better on gaps"
  ... -m module.baseline --profile tests_students/T7_profile.json --objective prefs,ects,compact   (T7b)
    ours = baseline (ects 32, prefs 1, days 4, gaps 5.0); required: ours better on placed
  ... -m module.baseline --profile tests_students/T7_nogpa_profile.json --objective compact,ects,prefs  (T7d)
    ours = baseline (ects 28, prefs 0, days 3, gaps 5.0); required: ours better on days
  wc -l TESTS.md -> 111; awk 'length>120' TESTS.md -> no output;
  bash supplementary/tools/check_limits.sh -> ok REPORT 231/250, TESTS 111/150, DECISIONS 84/100
Open questions for the member: none. Notes: (1) the full output names the avoided instructor (T5 required
  baseline); TESTS.md does not, as before. (2) --compact lines are up to ~122 chars and use commas; TESTS.md
  lines were re-typed in the Selection style, not pasted.
Decisions taken: none new (format from the assignment text; required baseline kept as M79 decided).
Next: review another worker's output when asked; end-of-work report.

## Review of b-validator (part 2)
Scope (read-only): REPORT.md `## Checks` baseline bullets (now lines 189-202), `## After the class` (209-218),
  AI use rows 20-21, supplementary/tools/make_zip.py SECTIONS. REPORT.md changed during the review (231 -> 234
  lines; same text, shifted by 3); line numbers below are for the 234-line version.
Checked OK: facts match TESTS.md and the baseline output (gaps T3 1 vs 2, T5 5 vs 9; required baseline 27 ECTS in
  T1/T5/T8, gaps 7/4/7 in T2/T4/T7c, 30 ECTS in T7, INVALID in T3 and T5, empty in T6). PDF asks are met: Checks
  says what the module gains and when it gains nothing; After the class says what was added, why not in the lab,
  what changed, and sits right before `## Other topics`. make_zip.py SECTIONS has 14 headings in the REPORT order;
  `make_zip.py --dry-run` -> "ok REPORT.md: the 14 '## ' sections, exact names, in order", 234/250 lines,
  every line <= 120 in all three files. No member names; the T5 instructor's surname is not in REPORT.md.
Findings:
1. MAJOR (TESTS vs REPORT count), line 199. TESTS.md has a Baseline/Scores entry for all 11 runs (T7a-d each),
   and "equal on every key" holds in 9 of 11. REPORT says "7 of 9 runs" (only the default-order runs, as
   `--all` prints them). Both are true, but the reader of TESTS.md sees 11 runs. Use the 11-run count, which is
   what TESTS.md shows. Replace line 199 with (104 chars):
   `- No gain: in 9 of 11 runs (T1, T2, T4, T6, T7a-d, T8) the assignment baseline equals ours on every key.`
2. MINOR, line 194: "it is valid in all 9 runs" -> "it is valid in all 11 runs" (TESTS.md has 11 baseline runs,
   all valid by the validator; T7b and T7d were also run: "Baseline valid: yes").
3. MINOR, line 196: "more courses in T7 (33 vs 30 ECTS" covers only T7a. Optional: "more courses in T7a/b (33/32
   vs 30 ECTS" (T7b: ours 32, required 30, "ours better on placed"). Fits if the line stays <= 120; else leave it.
4. MINOR (stale, not new text), lines 172 and 16: self-test is "27 cases"; `validator/selftest.py` now prints 32
   PASS lines and "0 failed" (also noted in handoffs/review.md). Proposed line 172 end: "Self-test: 32 cases,
   0 failed." and line 16: "32-case self-test, invalid cases made by hand". Owner (b-validator) should confirm
   the hand-made/function-level split before writing it.
5. INFO, line 21 / After the class: the after-class b-tests work was done by a fresh session (the in-class one
   could not be resumed). No change needed in REPORT; it is stated in this handoff.

## Fix after b-audit review (lead decision)
Applied b-audit findings 1 (T3, TESTS.md lines 33-34) and 2 (T5, lines 60-61) as proposed: the required
  baseline's verdict is now shown before "INVALID". Finding 3 (T1 title) not applied, by lead decision.
  Term "required baseline" used throughout. Evidence: wc -l TESTS.md -> 111; awk 'length>120' TESTS.md -> none.
