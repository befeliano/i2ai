# b-tests handoff — 2026-12-02 (step 3: all students run through module + validator)
Status: done for this round (blocked only on the load-cap question below)
Done: supplementary/tests_students/T1..T7.md (TESTS.md blocks, final text) and T1..T7_profile.json
  (contract section 2). T7_profile.json is a copy of examples/profile_objective_demo.json.
  Run outputs (git-ignored): supplementary/data/raw/test_runs/T*_sel.json, T*_val.json.
Claim: the module runs every student (exit 0); the validator accepts T3, T4, T5, T6 and rejects T1, T2,
  T7 (both objectives) for one reason only, load_cap (33 or 32 ECTS > 30). The blocks fit TESTS.md:
  longest line 112 chars, 52 lines in total.
Evidence (from supplementary/, repo .venv, live page, 2026-12-02 ~14:00):
  for t in T1..T7: ../.venv/Scripts/python -W ignore -m module.cli --profile tests_students/${t}_profile.json \
      --json --out data/raw/test_runs/${t}_sel.json                       -> exit 0 for all 7
  T7 again with --objective prefs,ects,compact --out .../T7b_sel.json     -> exit 0
  validator/: python validate.py --profile ../tests_students/<T>_profile.json --selection <sel>
    T1 exit=1 load_cap 33>30 | T2 exit=1 load_cap 33>30 | T3 exit=0 | T4 exit=0 | T5 exit=0 | T6 exit=0
    T7 exit=1 load_cap 33>30 | T7b exit=1 load_cap 32>30 (no other violation in any run)
  Module scores: T1 33 ECTS 4 d 6 h gaps; T2 33/4/5, not placed 152114012; T3 26/4/1, not placed 152116028;
    T4 23/2/1; T5 28/4/5, not placed 152114012; T6 0 ECTS, 8 YL courses, 5 d; T7 33 vs T7b 32 ECTS
    (152114023 <-> 152114012 swap). All match the hand enumeration done in step 1.
  Wording check: `wc -L tests_students/T?.md` -> max 112; `cat T?.md | wc -l` -> 52.

Findings for the owners (evidence above):
  F1 (M40, design): with cap 30 and no gpa, a 2nd-year's own compulsory set (33 ECTS) is always invalid.
     The profile in CONTRACT.md has no gpa field, so a student cannot reach the 45 cap at all.
  F2 (M79): the solver does not apply the cap yet (known, decision 13:54), hence T1/T2/T7 invalid.
  F3 (M79): T6 score shows "placed": 0 with 8 courses selected; YL courses all counted 0 ECTS, so the
     solver takes every offered YL course. Not wrong by the rules, but not a realistic master's load.
  F4 (M79, minor): module.parser prints a DeprecationWarning (datetime.utcnow) on Python 3.12 stderr.

Open questions for the member:
1. F1 load cap vs own-year set: (a) add an optional "gpa" field to the profile (contract bump, M79);
   (b) required compulsory courses do not count toward the cap; (c) keep it: T1/T2/T7 stay INVALID and
   the module must drop courses to reach 30. Changes T1, T2, T7 blocks.
2. T6 master's load: (a) leave as is and note it; (b) ask M79 for a max-courses field; (c) drop T6.

Decisions taken (from DECISIONS.md, 13:39-13:54; recorded by chief-b):
  13:51 | M40: test students = C1-C6 + member A's objective demo (C10 on T3 replaced by A's demo).
  13:39 | input = one JSON profile (CONTRACT.md s.2); unavailable hours and avoided instructors are hard;
          retake that does not fit drops the own-year course with least ECTS.
Next: after M40 answers 1-2 (and M79 adds the cap), rerun all 8 commands and update Selection/verdicts.
