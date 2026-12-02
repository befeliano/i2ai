# What the brief settles and what it leaves open — member B, 2026-12-02

## Settled by the brief (not ours to change)
- Input = the timetable link + the student's own input; output = course codes and sections.
- Any class year may use it; the page shows which courses each year takes (compulsory and elective).
- Student input can cover: when they are available; courses, instructors, course packages wanted/unwanted.
- No JSON is given; the pipeline reads the live page every time it runs.
- Where the page is silent, we decide (and log it).
- The objective is ours; we must justify it and show a changed objective changing a selection.
- Deliverables, sections, line limits, identity rules, upload only after part 2 opens (15:37).

## Open questions (each needs a member decision + a DECISIONS.md line)
Status: D = decided, O = open. Options are listed; the agents do not pick.

| # | Question | Options | Status |
|---|---|---|---|
| Q1 | Objective | a) most required ECTS placed; b) fewest campus days; c) fewest idle gaps; d) most preferences met; e) weighted sum / lexicographic order of these | O |
| Q2 | Which rules are hard | time clash (surely hard); availability; unwanted instructor; page overlays (lunch etc.) | O |
| Q3 | Input format | CLI flags; a JSON/YAML profile file; interactive prompts | O |
| Q4 | What is a "course package" | a) requirement group (Grup); b) elective group (SECMELI_GRUPLARI); c) a year's whole compulsory set; d) split sections P1+P2 | O |
| Q5 | Student identity fields | year only; year + curriculum (2021/2024); + list of passed/failed courses | O |
| Q6 | Equivalent courses (Turkish II vs special) | treat same Grup as "one of"; or ask the student | O |
| Q7 | Load cap (ECTS / hours) | page silent: no cap; fixed cap (e.g. 30 ECTS); student-given | O |
| Q8 | Retake does not fit (6 cases found) | drop the own-year course with fewest ECTS; one that is offered again later; ask the student; report infeasible | O |
| Q9 | TBD / rotating instructors vs "unwanted instructor" | TBD never matches; TBD treated as risky (soft penalty); rotation = any listed instructor | O |
| Q10 | Graduate courses for undergrads | never offered; offered only if asked; ranked low (current decision) | D (ranked low) |
| Q11 | Courses outside the spring semester number (Yarıyıl 5) | allow as elective; allow if in curriculum; ignore | O |
| Q12 | Several equally good selections | return one (tie-break rule); return top-k with scores | O |
| Q13 | How to prove validity | independent validator re-reads the page; unit tests on fixtures; manual check of 3 cases | O |
| Q14 | Single failed lower-year course | always placed (hard) | D |
| Q15 | More than one failed course | all hard; only the first hard; soft with high weight | O |
| Q16 | Elective count per group | page silent: student says how many; fixed per year; fill free slots | O |
