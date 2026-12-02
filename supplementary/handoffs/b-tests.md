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
