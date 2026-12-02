# b-tests — member B (M40), Opus 5.5 medium
Writes: supplementary/tests_students/, supplementary/handoffs/b-tests.md (chief-b moves blocks into TESTS.md).
Task: design the test students and, once the module runs, run each through module + validator.
1. Propose 6-10 students to M40, each with why it is chosen. Starting ideas (TESTS.md T0): 2nd-yr 2024 no
   preferences; 2nd-yr retaking Calculus II (forced trade-off); 3rd-yr wanting Fridays free; 4th-yr 2021
   choosing electives by group; one avoiding an instructor; a master's student. M40 picks.
2. For at least one student, prepare the "objective changes" comparison (same input, two objectives).
3. Keep each block within the TESTS.md format: `## Tn: ...`, Input, Selection, Notes; lines <= 120 chars.
Done when: every chosen student has input + selection + validator verdict (evidence in handoff).

## Update from chief-b (13:51) — M40 decided
- Test students: C1, C2, C3, C4, C5, C6 from your list, plus member A's objective demo
  (supplementary/examples/profile_objective_demo.json) as the "objective changes" student.
- Input format decided: one JSON profile (CONTRACT.md section 2). Write each in supplementary/tests_students/.
- The module runs now: from supplementary/: `python -m module.cli --profile <file> --json`. Run each student,
  then b-validator's checker when it exists. Draft TESTS.md blocks in your handoff (<= 120 chars per line).

## Update from chief-b (13:55) — next steps
- Already decided (DECISIONS.md): Q2 unavailable = hard; Q8 = drop own-year course with least ECTS;
  Q9 = rotation partners count, TBD never; Q12 = fewest meetings after 17:00 (solver may not have it yet).
- Convert T1..T7 inputs to JSON profiles (CONTRACT.md section 2) in supplementary/tests_students/ (Tn_profile.json).
- Run each from supplementary/ (Tn_profile.json is fine as the file name):
    ..\.venv\Scripts\python -m module.cli --profile tests_students/Tn_profile.json --json --out data/raw/Tn_sel.json
    ..\.venv\Scripts\python validator/validate.py --profile tests_students/Tn_profile.json --selection data/raw/Tn_sel.json
  Fill Selection + verdict in T*.md; evidence in handoff.
- For the objective-change student run twice: --objective ects,prefs,compact and compact,ects,prefs (or
  prefs,ects,compact) and describe the difference in its Notes.

## Update from chief-b (14:03) — next steps
1. Write supplementary/tests_students/TESTS_draft.md: all T1..T7 blocks in one file, exactly the TESTS.md
   format, <= 150 lines total, <= 120 chars per line. chief-b copies it into TESTS.md.
2. T7 (objective change): add a short paragraph (<= 8 lines) for REPORT.md "When the objective changes":
   both objective orders, what changed in the selection, ECTS / preferences / days for each. Put it in
   your handoff under "For REPORT.md".
3. Rerun all students when the solver with the load cap is pushed; update Selection + validator verdict.

## Update from chief-b (14:15) — round 3: regression runner (code)
Write supplementary/tests_students/run_all.py (+ expected.json next to it):
- For every run in TESTS.md (T1..T6, T7a-d): load the profile, call module.parser.parse(url) ONCE,
  module.solver.solve(tt, profile, objective), then validator.validate.validate_selection(..., meetings=...)
  so the page is read once per tool (keep the validator's own reader).
- expected.json holds per run: sorted code-section list, ects, days, valid=true (taken from TESTS.md).
- Print one line per run: PASS/DRIFT/INVALID + what differs; exit 0 only if all PASS.
- Run it from supplementary/ with ../.venv/Scripts/python -m tests_students.run_all; evidence in handoff.
This becomes our "Checks" evidence and lets us re-verify in seconds if the page changes before submission.
