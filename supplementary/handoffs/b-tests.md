# b-tests handoff — 2026-12-02 (step 2: test students written)
Status: blocked (waiting for the module and the validator to run the students)
Done: supplementary/tests_students/T1.md .. T7.md, one TESTS.md block each (## Tn / Input / Selection / Notes).
Claim: the 7 blocks fit the TESTS.md format: longest line 111 chars, 62 lines in total (limit 150 with
  blank lines between blocks). Expected behaviour in the Notes comes from hand enumeration, not from the module.
Evidence:
  - `wc -L T*.md` -> max 111; `wc -l T*.md` -> 62 total.
  - Scratch script (scratchpad, not in repo) over the git-ignored page copy supplementary/data/raw/page_audit.html:
    2nd-yr 2024: 16 clash-free combinations, all with 4 days and 6 h gaps (T1).
    Calculus II retake: fits only after dropping 152114012 (5 ECTS) or 152114023 (6 ECTS), section B only (T2).
    3rd-yr 2024: 24 clash-free with 152116028 (5 days, 28 ECTS), 12 without it (4 days, 26 ECTS) (T3, T7).
    152114012-A and -B both carry data-rotation-with naming the same two instructors (T5).
  - Correction to step 1: 152114012 is Formal Languages and Automata (2nd-yr), the rotating course; so the
    instructor in T5 may not be avoidable. C8 was not chosen; its rotation question now sits in T5.

Open questions for the member (they decide what T2, T3, T5, T7 should expect):
1. Q2: is "Friday unavailable" hard or soft? (a) hard, drop the Friday lab and report it; (b) soft, penalty.
2. Q8: which own-year course gives way to a retake? (a) fewest ECTS (-> 152114012); (b) ask the student;
   (c) report infeasible.
3. Q9: rotating instructors and "unwanted instructor": (a) any listed instructor counts; (b) only the one
   on the card.
4. Q12: tie-break among equal selections (T1 has 16 ties): (a) first in code/section order; (b) fewer late
   hours; (c) return top-k.

Decisions taken:
  2026-12-02 | M40 picked T1-T7 = C1 (no prefs), C2 (Calculus II retake), C3 (Friday free), C4 (4th-yr 2021
    electives), C5 (avoid instructor), C6 (master's), C10 objective comparison on C3 (most required ECTS vs
    fewest days). C7, C8, C9 not chosen.
  2026-12-02 | Test inputs written as plain English for now (does not settle Q3 input format).
Next: when the parser contract and module exist, convert the inputs to the chosen format, run each student
  through module + validator, fill Selection and verdict with command + output here.
