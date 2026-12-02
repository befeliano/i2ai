# a-mutation handoff — 2026-12-02 (a-solver session, task from M79 via chief-a)
Status: done

Done: supplementary/mutation/run_mutants.py (new). Outputs in data/raw/mutation/ (git-ignored):
<mutant>_<run>.json (selection) and .val.json (validator output); table in data/raw/mutation_table.md.

How it works: module/solver.py is never edited. For each mutant the script copies the current solver into a
temp dir, applies one exact text replacement (it stops if a pattern is not found exactly once, so a changed
solver cannot give a silent "survived"), runs `python -m module.solver` on one live page fetch, and judges
every output with validator/validate.py as a black box (validator code not read). Killed = at least one run
judged invalid. M0 (no change) is the control and must survive.

Runs per mutant (14): tests_students T1..T6, T7_nogpa, T7 (T7* also with prefs,ects,compact),
examples/profile_example, examples/profile_objective_demo, and 2 PROPOSED profiles (marked x:), kept in
mutation/profiles/ (in the repo, so the run is reproducible) and run by default:
- x:prop_equiv_retake = {"year": 2, "curriculum": "2024", "retakes": ["151012209"]}
- x:prop_equiv_year1  = {"year": 1, "curriculum": "2024"}

Claim: 7 of 8 mutants are killed. M7 is killed only by the proposed profiles. M2 survives every run: it
changes the result but the selection stays valid, so no validity check can catch it.

Evidence (from supplementary/):
```
$ ../.venv/bin/python mutation/run_mutants.py      # runs mutation/profiles/prop_*.json by default
| mutant | description                                   | result   | first kill (run: check)                   |
| M0 | original solver (control)                         | survived | -                                         |
| M1 | clash check between chosen sections off           | KILLED 13| T1: no_overlap 152114004-A / 152114014-A  |
| M2 | end inclusive: back-to-back = clash               | survived | -                                         |
| M3 | load cap 31 instead of 30                         | KILLED 5 | T1: load_cap "ECTS total 31 exceeds 30"   |
| M4 | retake not forced                                 | KILLED 4 | T7: retake_placed 152112017 missing       |
| M5 | unavailable hours ignored                         | KILLED 1 | T3: unavailable_avoided 152116028-A Fri   |
| M6 | avoid_instructors ignores rotation partners       | KILLED 1 | T5: unwanted_absent, 152114012-B          |
| M7 | equivalent courses may both be taken              | KILLED 2 | x:prop_equiv_retake, x:prop_equiv_year1:  |
|    |                                                   |          | no_equivalent_double (A.I.I.T. II,        |
|    |                                                   |          | Turk Dili II); none of B's profiles kill  |
| M8 | P1/P2: only the first meeting kept                | KILLED 5 | T7: no_overlap 152112017-B-P2 / 152114023 |
```
(Counts = runs judged invalid; the full table with every violation is in data/raw/mutation_table.md.)
M2 vs M0, same runs (ECTS M0 -> M2): example 30->29, demo 33->29, T1 29->28, T2 30->29, T5 28->26,
T6 9->6, T7 33->29, T7p 32->28. All 14 selections differ, and every one is still valid.

Survivors and missing tests (proposals for M40; tests_students/ was not changed):
1. M7: no test student can take two equivalent courses. Add a profile like x:prop_equiv_retake (2nd year
   retaking 151012209, whose twin 151014212 is own-year compulsory) or x:prop_equiv_year1 (1st year:
   Turkish II 151012213 / 151012214 share one group).
2. M2: the bug only makes the result worse. To catch it, the checks need an optimality check, either
   a) an expected score in TESTS.md per test (e.g. T1 8 courses / 29 ECTS; a drop = fail), or
   b) a "maximality" check in the validator: no not-selected required course fits next to the selection
      (no clash, within the cap). M2 leaves out courses that fit back to back, so b) would kill it.

Update (Windows fix): run_mutants.py reads/writes UTF-8 everywhere (errors="replace"), runs children with
PYTHONIOENCODING=utf-8 and PYTHONUTF8=1, never writes None. Rerun under LANG=C/LC_ALL=C with PYTHONUTF8 and
PYTHONIOENCODING unset: M0 survived; killed M1 14, M3 6, M4 4, M5 1, M6 1, M7 3, M8 5; M2 survived.
Counts grew because member B added T8, which now kills M7 too (no_equivalent_double, A.I.I.T. II).

Open questions for the member: none (proposals above go to M40).
Next: idle.
