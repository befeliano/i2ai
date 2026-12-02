# a-solver handoff — 2026-12-02 (round 3)
Status: done (round 2: M79 decisions Q1-Q5 applied, objective demo added)

Done:
- supplementary/module/solver.py — `solve(timetable, profile, objective=("ects","prefs","compact"),
  floor=True, prune=True) -> dict` (contract v1.0 section 3, plus explanation fields `kind`, `notes`,
  `search`, `reason`). Also `python -m module.solver TIMETABLE.json PROFILE.json [order] [--no-prune]
  [--no-floor]`. Stdlib only, Python 3.9. Called by module/cli.py unchanged.
- supplementary/examples/profile_objective_demo.json — student whose selection changes with the objective.
- Scratch (git-ignored): data/raw/sv_{a,b,c,d,e}.json profiles, sv_*.out.json, sv_check.py (exactness +
  overlap check), sv_show.py (pretty print). Input data/raw/timetable.json from the a-parser.

How it works:
- Slots: each retake (cannot be skipped); each own-year compulsory course = `type` compulsory in the
  student's template with `semester == 2*year` (spring; YL/Dk students: page column); courses with the same
  curriculum `group` share one slot (one of them); each course of a requested elective group (cap N); each
  want/extra course. Options = admissible sections (avoid courses/instructors, unavailable hours filtered;
  TBD never matches; P1+P2 are one option).
- Key (maximised, lexicographic): [placed requirements] (floor, default on) + user order + [graduate extras].
  "compact" = fewest days, then fewest idle gap minutes.
- Graduate courses (Q4, kept): offered to an undergraduate only if in want/extra; 0 ECTS, 0 prefs, own
  lowest key level, so taken only if nothing above gets worse.
- Tie-break (Q5, kept): among equal keys, the smallest sorted list of (code, section); so A beats B.
- Missing ECTS (Q3): counted 0 and one note per course in result `notes`, e.g.
  `'152118658: no ECTS in curriculum 2024, counted as 0'` (sv_d run). module/cli.py does not print
  `notes` today (grep finds no "notes" in cli.py) — for the cli owner to add if wanted.
- Exact: depth-first branch and bound. A branch is cut only (1) on a real clash, or (2) when an admissible
  upper bound of the key (remaining slots at their best ECTS/prefs, days can only grow, gaps >= 0) is
  strictly below the best key found. Neither removes the optimum. `prune=False` enumerates every
  clash-free assignment and returns the same answer (sv_check.py below).

Claim: on the real timetable, (a), (b), (c) each give a feasible selection with zero overlaps; pruned search
== full enumeration on 6 runs; the demo profile gives different selections for ects,prefs,compact and
prefs,ects,compact.

Evidence (from supplementary/, P=../.venv/bin/python):
```
$ $P -m module.solver data/raw/timetable.json data/raw/sv_a.json > data/raw/sv_a.out.json
$ $P data/raw/sv_show.py data/raw/sv_a.out.json            # (a) {"year":2,"curriculum":"2024"}
['ects', 'prefs', 'compact'] feasible=True {'placed': 9, 'ects': 33, 'prefs': 0, 'days': 4, 'gaps': 6.0}
  (the 8 sections of the column-rule run below + 151014212-A compulsory 2ECTS Thu 19-21)
$ ... sv_b.json                                              # (b) + "retakes":["152112017"]
['ects', 'prefs', 'compact'] feasible=True {'placed': 9, 'ects': 33, 'prefs': 0, 'days': 4, 'gaps': 5.0}
  151014212-A compulsory 2ECTS Thu 19-21
  152112017-B retake 5ECTS Wed 15-17 Thu 11-13
  152114004-A compulsory 5ECTS Tue 09-12
  152114014-B compulsory 2ECTS Tue 15-17
  152114015-A compulsory 5ECTS Mon 13-16
  152114020-B compulsory 2ECTS Tue 13-15
  152114021-A compulsory 4ECTS Wed 09-12
  152114023-B compulsory 6ECTS Thu 13-16
  152114024-B compulsory 2ECTS Wed 13-15
  NOT PLACED 152114012: 152114012-A clashes with 152114023-B (Thu 13:00-16:00); 152114012-B clashes
    with retake 152112017-B (Thu 11:00-13:00)
$ ... sv_c.json compact,ects,prefs                          # (c) = (b) + Friday 08:00-22:00 unavailable
['compact', 'ects', 'prefs'] feasible=True {'placed': 9, 'ects': 33, 'prefs': 0, 'days': 4, 'gaps': 5.0}
c selection == b selection        (2nd year has no Friday class; 4 days is the minimum)
$ ... sv_c.json compact,ects,prefs --no-floor               # literal order, kept as an option (Q1)
  -> placed 3, ects 13, 2 days: the "take almost nothing" answer the floor prevents
$ $P data/raw/sv_check.py
sv_a.json ects,prefs,compact ... 'ects': 33 ... overlaps=0 pruned==full:True
sv_b.json ects,prefs,compact ... 'ects': 33 ... overlaps=0 pruned==full:True
sv_c.json compact,ects,prefs ... 'ects': 33 ... overlaps=0 pruned==full:True
sv_c.json prefs,compact,ects ... 'ects': 33 ... overlaps=0 pruned==full:True
sv_d.json ects,prefs,compact ... 'ects': 26 ... overlaps=0 pruned==full:True
sv_d.json compact,ects,prefs ... 'ects': 26 ... overlaps=0 pruned==full:True
```
Q2 change (own year = template semester 2*year instead of the page column), all years and both templates:
```
2024 1 only column: ['151014212'] only semester: []      2021 1 only column: ['151014212'] only semester: []
2024 2 only column: [] only semester: ['151014212']      2021 2 only column: [] only semester: ['151014212']
2024 3 only column: ['152115037'] only semester: []      2021 3 only column: [] only semester: []
2024 4 / 2021 4: no difference
```
- 2nd year 2024: Atatürk II special section 151014212 (1st-year column, Yarıyıl 4) is now compulsory and
  placed (Thu 19-21): 8 -> 9 courses, 31 -> 33 ECTS, gaps 3 -> 6 h. It is alone in its group for semester 4
  (the regular 151012209 is Yarıyıl 2), so no "one of" choice applies. 1st year loses it (they take 151012209).
- 3rd year 2021 (sv_e): identical before and after (7 courses, 28 ECTS, 5 days, gaps 1 h).
- 3rd year 2024: Design Processes 152115037 (Yarıyıl 5, autumn) is no longer offered as compulsory.

Objective demo (examples/profile_objective_demo.json: 2nd year 2024, retake Calculus II, wants Formal
Languages 152114012). The retake forces one of Formal Languages (5 ECTS) / OOP II 152114023 (6 ECTS) out.
```
$ python -m module.cli --profile examples/profile_objective_demo.json --objective ects,prefs,compact
  ... 152114023 B 6 OBJECT ORIENTED PROGRAMMING II ... total 33
Not placed (1)
  152114012   152114012-A clashes with 152114023-B (Thu 13:00-16:00); 152114012-B clashes with retake
    152112017-B (Thu 11:00-13:00)
Score: placed=9, ects=33, prefs=0, days=4, gaps=5.0
exit=0
$ python -m module.cli --profile examples/profile_objective_demo.json --objective prefs,ects,compact
  ... 152114012 A 5 BİÇİMSEL DİLLER VE OTOMATA ... total 32
Not placed (1)
  152114023   152114023-A clashes with retake 152112017-B (Thu 11:00-13:00); 152114023-B clashes with
    152114012-A (Thu 13:00-16:00)
Score: placed=9, ects=32, prefs=1, days=4, gaps=5.0
exit=0
```
(The other 8 sections are the same in both runs: 151014212-A, 152112017-B, 152114004-A, 152114014-B,
152114015-A, 152114020-B, 152114021-A, 152114024-B. Both runs fetched the live page.)

Round 3 (contract v1.2), module/solver.py:
- Hard load cap: 30 ECTS, 45 if gpa >= 3.00 (gpa null -> 30; bad gpa -> input error). Options that would
  exceed it are skipped in the search; bound uses min(ects, cap). Cut courses: not_placed reason
  "<code>-<sec>: load cap 30 ECTS (selection 30 + 2 > 30)". Score/output carry `load`, `load_cap`.
- ECTS null in own curriculum -> T+U of own (else other) template; no T+U at all (graduate, '*') -> weekly
  class hours. A note per course. Graduate courses: objective ECTS 0 (Q4), cap load = that value.
- Equivalence: a retake covers its curriculum group; a wanted course of an own-year compulsory group joins
  that slot. Tie-break: fewest meetings ending after 17:00, then smallest (code, section) list.
  schema_version "1.2". Q9 needed no change (rotation_with already matched, TBD never matches).
Evidence: data/raw/sv_check.py, 13 runs (sv_a-e, sv_g gpa 3.2, sv_eq, sv_eq2, both examples, demo x2):
  all feasible, overlaps=0, over_cap=False, pruned==full:True. profile_example: 8 courses, 30 ECTS;
  validator/validate.py -> valid true, no violations, "ECTS total 30, cap 30 (gpa=2.75)".
  Demo: at cap 30 both orders give the same selection; with gpa 3.2 (cap 45) 33 vs 32 ECTS again,
  validator valid for both.

Round 4: missing-ECTS order own ECTS > other template ECTS > T+U > weekly class hours (152118658 -> 4);
examples/profile_objective_demo.json has "gpa": 3.2 (M79 OK). sv_check 13 runs: all pruned==full, no clash,
none over cap. Demo 33 (152114023) vs 32 (152114012), validator valid. Member B's T1-T7 (scratch profiles
data/raw/T*_profile.json built from tests_students/*.md, no JSON profiles exist there): all valid.

Round 5 (drill A3, b-drill.md): not_placed names every real cause per section: causes found before the
search (unavailable hours, avoided instructor, no meetings) plus clash AND load cap for each admissible
section; elective courses with no admissible section now appear in the group reason. Page
`warnings` (contract v1.3) are copied into notes as "page: ...". Evidence: example ->
"152114023-A: clashes with retake 152112017-B (Thu 11:00-13:00) and load cap 30 ECTS (selection 30 + 6 > 30)",
"152117130-A: Fri 14:00-17:00 is in unavailable hours" (was missing); sv_check 13/13 pruned==full;
mutation M0 survived, M1-M8 unchanged; validator on example valid.

Round 6 (M79 via chief-a, solver back in our area): alternatives() step 1 = best selection whose
elective set differs from, and is not a subset of, every earlier scenario's (one exact search each);
step 2 = old ranking (_ranked_alternatives) when step 1 finds none. Evidence: year 3, 2024, electives
{"Teknik Seçmeli 2": 1}, live page -> 152118634-A / 152118635-A / 152118660-A, 30 ECTS, 4 days, 2 h
each, validator valid x3. run_all 11 PASS 0 DRIFT; selftest 0 failed; sv_check 13/13 pruned==full;
mutation verdicts unchanged; T1-T8 scenarios=3 <= 0.01 s each, same scenarios as the old code.
("Teknik Seçmeli 1" has only 152117135 on the page, so it cannot give 3 different electives.)

Part 2 step 2 (2026-12-02, after class; M79 via chief-a): supplementary/module/baseline.py (new; solver.py
unchanged, last modified 15:35). baseline(): the courses of our selection, sorted by code, sections in page
order, first clash-free combination; all wishes ignored. score(): the solver's key and score dict for any
selection (model built with the hard wishes removed, prefs kept); compare() names the first key that differs.
The validator judges the baseline on the same page copy (--html), so one fetch per run.
Claim: on T1-T8 the baseline is never better; ours wins on gaps for T3 (1.0 vs 2.0 h) and T5 (5.0 vs 9.0 h),
equal on every key for the other 7; every baseline is valid. Our score from score() equals the solver's for
all 9 profiles. Because the baseline reuses OUR courses, wishes that drop a course (Friday, avoided
instructor) also shape the baseline; a busy-hours profile shows the baseline breaking a hard wish:
data/raw/bl_neg.json -> "Baseline valid: no (unavailable_avoided: 152114014-A Tue 11:00-13:00 ...)".
Evidence (from supplementary/, ../.venv/bin/python):
  -m module.baseline --all tests_students -> 9 blocks, 0 lines over 120 chars, 1.35 s wall in total
  (one page fetch + 9 validator runs); solve + baseline + scoring 0.000-0.006 s per student
  tests_students/run_all.py -> 11 PASS, 0 DRIFT, 0 INVALID of 11; validator/selftest.py -> 0 failed;
  data/raw/sv_check.py -> 13/13 pruned==full:True

Strong baseline (M79, 19:0x, keep both): baseline_required(): retakes + own-year compulsory slots (one
course per curriculum group, solver's model) + elective quota (first N in code order); no wish at all; courses
in code order, sections in page order, first section with no clash and within the load cap; else dropped
(listed with the cause). Printed after the 3 TESTS lines as "Baseline (required, no wishes): ...".
Claim (T1-T8): ours better on ects (T1, T5, T8: 27 vs 29/28/29 ECTS, cap drops 152114023), gaps (T2,
T4, T7_nogpa), placed (T7: greedy retake section 152112017-A blocks 2 courses), wanted (T6, YL: no
requirements, empty baseline). T3: the required baseline is better on placed (7 vs 6 courses) but INVALID
(152116028-A in unavailable Friday hours); T5: also INVALID (avoided instructor teaches 152114012-A).
Evidence: --all tests_students -> 0 lines over 120 chars, ~1.6 s wall (1 fetch, 18 validator runs);
ours_matches_solver True x9; run_all 11 PASS 0 DRIFT; selftest 0 failed; sv_check 13/13; solver.py unchanged.
Review fixes: Scores verdict names an invalid baseline ("baseline better on placed, but baseline INVALID
(unavailable_avoided)"; "equal, but baseline INVALID (...)"); --compact = Baseline + Scores + one Required
baseline line per student (35 lines for T1-T8 vs 102 in full form, 0 over 120 chars); score() matches by
page id + section (code "*" = "*@1" / "*@3": a selection with "*"-A and "*"-* scores 2 courses).

Open questions for the member:
1. Graduate and '*' courses reach an undergraduate via want_courses too, not only extra_courses (M40 rule).
2. T7 asks for Friday as a SOFT wish; the profile has only hard unavailability.

Decisions taken (for chief-b to log):
- 13:50 | M79 | brief decisions: lexicographic ects > prefs > compact (days, gaps), order a parameter; hard
  rules (no overlap, P1+P2, retakes, unavailable, avoid courses/instructors, TBD never matches); overlays
  ignored; same group = one course; N electives per group; graduate only if asked, ranked low; exact search.
- 14:20 | M79 | Q1: required-first floor stays the default; --no-floor kept; objective demo uses prefs.
- 14:20 | M79 | Q2: own-year compulsory = template semester == 2*year (spring), not the page column.
- 14:20 | M79 | Q3: missing ECTS counts 0, a note per course in the result.
- 14:20 | M79 | Q4/Q5: keep graduate rank (lowest level, 0 ECTS/prefs) and tie-break (smallest code/section).

- 15:xx | M79 | Q1 cap 30/45 by gpa, hard; Q2 missing ECTS = T+U; Q3 equivalence fix; Q12 tie-break
  fewest meetings after 17:00; Q9 rotation partners match, TBD never (via chief-a).
- round 4 | M79 | ECTS order own > other template > T+U > class hours; demo profile gets gpa 3.2.

Next: idle; available for validator fixtures or further objective demos.
