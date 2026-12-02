# a-solver handoff — 2026-12-02 14:10
Status: done (waiting for M79 on the open questions below)

Done:
- supplementary/module/solver.py — `solve(timetable, profile, objective=("ects","prefs","compact"),
  floor=True, prune=True) -> dict` (contract v1.0 section 3, plus explanation fields `kind`, `notes`,
  `search`, `reason`). Also `python -m module.solver TIMETABLE.json PROFILE.json [order] [--no-prune]
  [--no-floor]`. Stdlib only, Python 3.9. Matches the call made by module/cli.py.
- Scratch (git-ignored): data/raw/sv_{a,b,c,d}.json (profiles), sv_*.out.json, sv_check.py (exactness
  + overlap check), sv_show.py (pretty print). Run on data/raw/timetable.json from the a-parser.

How it works (for M79):
- Slots: each retake (no "skip" option), each own-year compulsory course (equivalent courses = same
  curriculum `group` share one slot, e.g. 151012213/151012214 Turkish II), each course of a requested
  elective group (group cap = N), each want/extra course. Options = admissible sections (avoid rules,
  unavailable hours and avoided instructors already filtered; TBD never matches; P1+P2 are one option).
- Key (maximised, lexicographic): [placed requirements] + user order + [graduate extras] ; then the
  tie-break: smallest sorted list of (code, section). "compact" = fewest days, then fewest gap minutes.
- Exact: depth-first branch and bound. A branch is cut only (1) on a real clash, or (2) when an
  admissible upper bound of the key (remaining slots at their best ECTS/prefs, days can only grow,
  gaps bounded by 0) is strictly below the best key found. Neither cut can remove the optimum.
  Checked: `prune=False` enumerates every clash-free assignment and returns the same answer.

Claim: on the real timetable, (a), (b), (c) each return a feasible selection with zero overlaps, and
the pruned search equals full enumeration on 6 profile/objective runs.

Evidence:
```
$ P=../.venv/bin/python   # from supplementary/
$ $P -m module.solver data/raw/timetable.json data/raw/sv_a.json > data/raw/sv_a.out.json
$ $P data/raw/sv_show.py data/raw/sv_a.out.json          # (a) {"year":2,"curriculum":"2024"}
['ects', 'prefs', 'compact'] feasible=True {'placed': 8, 'ects': 31, 'prefs': 0, 'days': 4, 'gaps': 3.0}
  152114004-A compulsory 5ECTS Tue 09-12
  152114012-A compulsory 5ECTS Thu 13-16
  152114014-B compulsory 2ECTS Tue 15-17
  152114015-A compulsory 5ECTS Mon 13-16
  152114020-B compulsory 2ECTS Tue 13-15
  152114021-A compulsory 4ECTS Wed 09-12
  152114023-A compulsory 6ECTS Thu 09-12
  152114024-B compulsory 2ECTS Wed 13-15
$ ... sv_b.json   # (b) same + "retakes":["152112017"]
['ects', 'prefs', 'compact'] feasible=True {'placed': 8, 'ects': 31, 'prefs': 0, 'days': 4, 'gaps': 2.0}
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
$ ... sv_c.json compact,ects,prefs   # (c) = (b) + Friday 08:00-22:00 unavailable
['compact', 'ects', 'prefs'] feasible=True {'placed': 8, 'ects': 31, 'prefs': 0, 'days': 4, 'gaps': 2.0}
  (same 8 sections as (b), same NOT PLACED 152114012)
$ ... sv_c.json compact,ects,prefs --no-floor     # literal order, no "placed" level first
['compact', 'ects', 'prefs'] feasible=True {'placed': 3, 'ects': 13, 'prefs': 0, 'days': 2, 'gaps': 0.0}
  152112017-B retake, 152114023-B, 152114024-B ; 6 own-year courses NOT PLACED ("fits but lowers the objective")
$ $P data/raw/sv_check.py
sv_a.json ects,prefs,compact feasible=True score={'placed': 8, 'ects': 31, 'prefs': 0, 'days': 4, 'gaps': 3.0}
  overlaps=0 pruned==full:True leaves 32 vs 2499 (0.00s vs 0.01s)
sv_b.json ects,prefs,compact ... 'gaps': 2.0} overlaps=0 pruned==full:True leaves 88 vs 1224
sv_c.json compact,ects,prefs ... 'gaps': 2.0} overlaps=0 pruned==full:True leaves 106 vs 1224
sv_c.json prefs,compact,ects ... 'gaps': 2.0} overlaps=0 pruned==full:True leaves 106 vs 1224
sv_d.json ects,prefs,compact ... {'placed': 5, 'ects': 26, 'prefs': 1, 'days': 3, 'gaps': 0.0} overlaps=0
  pruned==full:True leaves 4 vs 95
sv_d.json compact,ects,prefs ... same, overlaps=0 pruned==full:True leaves 4 vs 95
```
(sv_d = 4th year, retake 152114015, 3 of "Teknik Seçmeli 2" + 1 non-technical, avoid TBD, want/extra,
Monday morning unavailable.) Also checked by hand: a retake whose every section is in unavailable hours
gives feasible:false with the reason; an unknown objective key raises ValueError; 1st year 2024 takes
only one of each equivalent pair (Turkish II, Atatürk II).

Why (b) drops 152114012 (Formal Languages, 5 ECTS): with either Calculus II section, Formal Languages
and OOP II (152114023) cannot both fit on Thursday, so one goes; losing 5 ECTS beats losing 6.

Open questions for the member (M79):
1. Requirement floor (I added it; please confirm). Read literally, ["compact","ects","prefs"] prefers
   "take almost nothing" (output above: 3 courses, 2 days). Options: a) keep the floor: first maximise
   the number of placed requirements (retakes + compulsory + elective quota), then the chosen order
   (current default, `floor=True`); b) literal order (`--no-floor`), accept degenerate answers;
   c) compact may only cost up to k ECTS. With the floor, (c) gives the same selection as (b) on this
   page (Friday is empty for 2nd year; 4 days is the minimum), so to show "the objective changes the
   selection" we need another student: e.g. a 3rd year with electives, or option c.
2. Own-year = page column (`data-sinif`) == student year (current). Alternative: curriculum Yarıyıl
   == 2*year. Difference: Atatürk II special 151014212 sits in the 1st-year column with Yarıyıl 4.
3. ECTS missing in the student's template (non-technical electives, `*` courses, 4th-year technical
   electives not in 2024): counted 0 (your rule) — which means electives are placed only through the
   floor/quota, never for ECTS. Options: a) keep 0; b) use the other template's ECTS; c) a fixed default.
4. Graduate courses (only if in want/extra): currently 0 ECTS, 0 prefs, own lowest key level (taken only
   if nothing above gets worse). Options: a) keep; b) give them prefs credit like other wanted courses.
5. Tie-break reading: smallest sorted (code, section) list, so section A wins over B when all else ties.
   OK, or prefer another rule (e.g. earlier start times)?

Decisions taken (given in the brief, implemented; for chief-b to log):
2026-12-02 13:50 | M79 | lexicographic objective, default ects > prefs > compact (days, then gaps), order is a
  parameter; hard: no minute overlap, P1+P2 together, retakes always placed (else feasible:false + reason),
  unavailable hours, avoid courses/instructors (substring, Turkish casefold, TBD never matches); overlays ignored;
  one section per course; same curriculum group = one course; electives exactly N per group (fewer if impossible);
  graduate courses only if asked, ranked low; deterministic tie-break code then section; exact search.

Next: wait for M79 on Q1-Q5; adjust defaults; help the validator owner with fixtures if asked.
