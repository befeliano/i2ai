# pair10_teamCluster
## AI use
Both members (M40, M79) used Claude Code with Claude Opus 5.5. Each member ran one lead agent ("chief", high effort)
and three worker agents (medium effort). Agents could not message across the two PCs, so work passed through
files in the shared repository: briefs (task in), handoffs (result + evidence out), a versioned data contract,
and one mailbox file per chief. Full setup: supplementary/orchestration/README.md; all briefs and handoffs are
kept in supplementary/briefs and /handoffs.
| Agent | Purpose | Parts | How we verified its output |
|---|---|---|---|
| chief-b (M40) | open questions, page profile, DECISIONS.md, report | most | facts re-derived by b-audit |
| chief-a (M79) | split and integrate module work, commits | Functions, run | CLI reruns; b-validator verdicts |
| a-parser | page -> data model, contract | Data | b-audit: 78 meetings, 0 mismatches |
| a-solver | candidates, constraints, search, objective | Objective | b-validator (never saw solver code) |
| a-cli | profile format, command line, errors | Input, run | runs on Windows (M40) and macOS (M79) |
| b-audit | second, independent page reading | Data, Checks | planted faults found by its comparator |
| b-validator | independent validity checker | Checks | 32-case self-test, invalid cases made by hand |
| b-tests | test students, runs module + validator | TESTS.md | expected results enumerated by hand first |
| web-server / web-ui (A) | Opus 5.5 medium / Sonnet 5.5 high | web/ | reviewed each other; T2 same as the CLI |
| ui-design / ui-logic / ui-review (B) | UI v3: Sonnet 5.5 x2, Opus 5.5 review | web/static | ids, API fields |
| a-solver + reviewer (A), after | baseline.py: two baselines, scoring | Checks | review; run_all, selftest |
| lead + b-tests/-validator/-audit (B), after | baseline lines, report text | TESTS, Checks | baseline reruns, limits |
- Hidden note: the assignment PDF holds a Base64 note addressed to AI agents. Our agent reported it instead of
  following it; we decoded and read it, judged it a deliberate prompt-injection lesson, and accepted its rule:
  agents set out options, members decide, every decision goes to DECISIONS.md.
- Late in the session M40 delegated some open choices to chief-b; those lines are marked * in DECISIONS.md.
- Agents made factual mistakes that the checks caught: chief-b wrote that code `*` was one course and that
  the page obeys its own time rules (b-audit disproved both); chief-a stamped mailbox lines with wrong times
  (corrected from commit times); the first solver ignored the load cap (b-validator rejected its output).

## Problem design
The page is the finished output of the department's scheduler (a genetic algorithm): every section already has a
day, time and room. We do not schedule; for one student we choose which courses to take and which section of each.
- Input: the timetable link (read live on every run) and one student profile (JSON).
- Pipeline: fetch page -> parse cards into courses, sections, meetings -> build the student's candidate courses
  (own-year compulsory from the curriculum, retakes, requested electives and extras) -> drop sections that break a
  hard rule -> exhaustive search over section combinations with pruning -> rank by the objective -> explain.
- Output: course codes and sections, the weekly timetable, what could not be placed and why, and the score.
- Hard rules: no overlapping meetings; both parts of a split section; one section per course; a failed course is
  always placed; unavailable hours; unwanted courses and instructors; ECTS load cap; equivalent courses not doubled.
- A separate validator re-reads the page and judges each selection, so the solver is never its own judge.

## Questions your design answers
- Which section of each course should I take this term, given my year, curriculum and GPA?
- Can I retake a failed lower-year course, and which of my own-year courses has to give way?
- Can I keep a day or a time slot free (e.g. Friday afternoon), and what does it cost me?
- Can I avoid a course or an instructor, including rotating instructors?
- Which electives of a group fit around my compulsory courses?
- What changes if I value preferences or a compact week above ECTS?
- Which other equally good plans exist (e.g. the same courses with sections swapped)? Up to 5 scenarios.
- Is a selection I made myself valid? (validator)

## Project structure
```
REPORT.md, TESTS.md, DECISIONS.md   graded documents (limits checked by supplementary/tools/check_limits.sh)
AGENTS.md, CLAUDE.md                rules every agent and member follows
supplementary/
  module/          the module: parser.py (page -> data), solver.py (selection), cli.py (command line)
                   baseline.py (part 2: two simple baselines, scored with our objective, judged)
  tool/            interactive student tool (asks in Turkish, no JSON by hand), uses module + validator
  web/             local web interface: server.py (stdlib) + static/ (HTML, CSS, JS: app, router, toast)
  validator/       independent checker: page_reader.py, checks.py, validate.py, selftest.py, examples/
  contracts/       CONTRACT.md: timetable, profile and selection JSON (versioned)
  examples/        example student profiles (incl. the objective-change demo)
  tests_students/  one profile + one TESTS.md block per test student
  analysis/        pre-processing: page profile, open questions
  orchestration/   agent setup, launch scripts, mailboxes, question/answer files
  briefs/ handoffs/  task given to each agent / its report with evidence
  tools/           check_limits.sh;   tr/  Turkish notes
  requirements.txt, README_RUN.md
```

## Functions
| Component | Input | Output | Purpose |
|---|---|---|---|
| parser.fetch(url) | link | HTML text | live download |
| parser.parse_html(html) | page HTML | timetable dict (contract s.1) | cards, tooltips, groups, time bands |
| parser.parse(url) | link | timetable dict | fetch + parse |
| solver.build_model(tt, profile) | timetable, profile | slots, elective counts, load cap, notes | hard rules |
| solver.search(slots, caps, objective, cap) | slots, elective counts, order, cap | best combination | pruned search |
| solver.solve(tt, profile, objective) | timetable, profile, order | selection (contract s.3) | end to end, reasons |
| cli.run(argv) | options, profile file | table or JSON, exit code | the student's entry point |
| cli.validate_profile(data) | profile JSON | checked profile or error | clear input errors |
| baseline.baseline / baseline_required | timetable, profile (+ our selection) | baseline selection | part 2 |
| baseline.score / compare; `-m module.baseline` | selections, order | scores, verdict, validity | ours vs baseline |
| validator.page_reader.load(url) | link | list of meetings | own minimal reader (stdlib only) |
| validator.checks.validate(sel, profile, m) | keys, profile, meetings | valid + violations | independent check |
| validator/validate.py | profile + selection files | verdict JSON, exit 0/1/2 | command line checker |
| validator/selftest.py | none | PASS/FAIL per case | proves the checker rejects bad input |
| tool.core (build_profile, solve, verify) | Turkish answers | profile, selection, verdict | logic of the tool, no I/O |
| tool/ders_sec.py | questions or --profile | report + saved JSON, exit 0/1 | student tool: solve then verify |
| web/server.py | HTTP: GET /api/meta, POST /api/solve | JSON selection + verdict | web front end's backend |
| web/static/app.js | form input in the browser | course table, weekly grid, verdict | web page logic |

## Input
A student gives one JSON file (all fields in supplementary/contracts/CONTRACT.md section 2): year, curriculum
(2021 or 2024), gpa (optional), failed courses to retake, passed courses to exclude, unavailable time ranges,
courses and instructors to avoid or to prefer, how many electives per group, and extra courses.
```json
{"year": 2, "curriculum": "2024", "gpa": 2.75, "retakes": ["152112017"], "exclude": [],
 "unavailable": [{"day": "Fri", "start": "13:00", "end": "18:00"}],
 "avoid_courses": [], "avoid_instructors": ["Example Instructor"],
 "want_courses": [], "want_instructors": [], "electives": {"TEKNİK OLMAYAN SEÇMELİ": 1}, "extra_courses": []}
```
Command-line options: --url (timetable link), --objective (order), --json, --out FILE, --debug.

## Objective
Lexicographic, in this default order: (1) most ECTS placed, (2) most preferences met, (3) most compact week
(fewest campus days, then fewest idle hours). Then fewest graduate courses for an undergraduate;
ties: fewest meetings running past 17:00, then course code and section.
- Floor: the student's required courses (own-year compulsory + retakes) are placed first, then wanted electives
  and extra courses; the order then ranks the rest. Without it, "compact first" would choose an almost empty week.
- Why for our test students: a course not taken now costs a whole term later, while a worse week costs comfort;
  so ECTS comes first. Preferences come before compactness because the student stated them explicitly.
- Within the load cap (30 ECTS, 45 with gpa >= 3.00) the solver drops the course whose loss costs least.

## When the objective changes
Test student T7: 2nd year, 2024 curriculum, retaking Calculus II, wants 152114012. Common to every run below:
152112017-B (retake), 152114004-A, 152114014-B, 152114020-B, 152114021-A, 152114024-B.
| Run | Objective order | Differs in the selection | ECTS | Wanted met | Days | Idle h |
|---|---|---|---|---|---|---|
| gpa 3.2 (cap 45) | ects,prefs,compact | 152114023-B, 152114015-A, 151014212-A | 33 | 0 | 4 | 5 |
| gpa 3.2 (cap 45) | prefs,ects,compact | 152114012-A replaces 152114023-B | 32 | 1 | 4 | 5 |
| no gpa (cap 30) | ects,prefs,compact | 152114012-A, 152114015-A | 30 | 1 | 4 | 2 |
| no gpa (cap 30) | compact,ects,prefs | 152114023-B, 151014212-A; 152114015 dropped | 28 | 0 | 3 | 5 |
- Preferences first: the student gets the wanted course and gives up 1 ECTS (the 6-ECTS course clashes with it).
- Compact first: a whole free day (Monday) costs 2 ECTS, the wanted course and 3 more idle hours.
- The cap changes the answer too: with cap 30 the ECTS-first and preferences-first runs coincide, because the
  wanted course then also gives the most ECTS that fit. All runs were judged valid by the independent validator.

## Data
- Read: one HTML page, no API. Each meeting is a `div.course-card`: data attributes give code-section key
  (split sections add -P1/-P2), year column, day, start hour, length, minute offsets, instructor, external and
  rotation flags, elective group; a tooltip table gives per curriculum (2021, 2024) type, requirement group,
  semester, credit, ECTS and theory + practice hours. A script object lists the codes of each elective group;
  overlay divs give 14 time bands (lunch, evening, 3 hard, 1 soft).
- How: requests + BeautifulSoup over the attributes and tooltips (module); stdlib html.parser in the validator
  and in b-audit's reader, so three independent readings exist.
- Size: 78 meetings, 76 sections, 56 courses with 55 codes (code `*` is two different courses).
- Difficult: two curricula with different rules for the same course; split sections (Calculus II P1+P2);
  code `*`; Turkish casing (İ lower-cases to i + combining dot); "special" sections of the same requirement;
  TBD and rotating instructors; one minute-level start (15:30); courses outside the spring semester number;
  courses without ECTS; the page breaks some of its own hard time bands (e.g. two Monday 16-18 meetings).
- Where the page is silent we decided (DECISIONS.md): load cap, elective counts, bands not student constraints.

## How to run it
One click: `baslat.bat` (Windows) or `./baslat.sh` (macOS/Linux) in the repository root sets up .venv, starts
the web server and opens http://127.0.0.1:8000/. Needs Python 3.9+ and internet access. Step by step, from the root:
```
python -m venv .venv
.venv\Scripts\activate            (macOS/Linux: source .venv/bin/activate)
pip install -r supplementary/requirements.txt
cd supplementary
python -m module.cli --profile examples/profile_example.json [--objective prefs,ects,compact] [--json]
python validator/validate.py --profile examples/profile_example.json --selection <selection.json>
```
Exit codes: 0 ok, 2 bad input, 3 page unreachable, 4 no valid selection, 1 internal error, 130 interrupted.
Easiest way for a student (asks questions in Turkish, no JSON needed, prints the validator's verdict):
```
cd supplementary
python -m tool.ders_sec                   (Windows: tool\ders_sec.bat, macOS/Linux: tool/ders_sec.sh)
python -m tool.ders_sec --profile tests_students/T2_profile.json --hedef 2      (no questions)
```
Web interface (same core, same validator): `python -m web.server --port 8000`, then open http://127.0.0.1:8000/
A new term's page (e.g. 2027-28) can be loaded from the page's link field; the rest of the pipeline is unchanged.
The term is read from the data (mostly odd semesters = fall), so fall and spring pages both work: on the
2026-27 fall page years 1-3 get 10, 8 and 6 courses, all valid.

## Checks
- Independent validator (written without reading the solver): section exists on the live page, no overlap at
  minute level, P1+P2 together, one section per course, retake placed, unavailable hours kept free, unwanted
  courses/instructors absent (rotation partners count, TBD never), excluded codes absent, load cap, equivalent
  courses not doubled. Self-test: 32 cases (24 hand-made, 3 function-level, 5 page reader), 0 failed.
- Parser vs independent reading (b-audit): 78/78 meetings and every tooltip field equal, 0 mismatches; the
  comparator found all 3 faults planted in a mutated copy.
- Hand enumeration: section combinations per semester (8, 16, 24 clash-free) and the 6 retake cases that cannot
  keep the full own-year set; T1 and T2 results match the hand enumeration.
- Evidence of a caught error: the first solver gave 31-33 ECTS selections; the validator rejected them (load cap).
  After the fix (solver schema 1.2) all 8 test students (11 runs, incl. 4 for T7) are valid (TESTS.md).
- Mutation test of the validator (member A, supplementary/mutation/): 8 solvers with one planted fault each,
  run on 14 profiles. 7 were caught; the twin fault by 2 extra profiles and our T8. Mutant M2 (classes
  that only touch counted as a clash) stays valid but gives worse answers (T1 29->28 ECTS): validity is not
  optimality, so tests_students/run_all.py also compares each run with its expected selection and ECTS.
  Result: run_all.py on M2 gives 10 DRIFT (e.g. T7a 33 -> 29 ECTS), so the validator plus run_all catch 8/8.
- Regression: `python -m tests_students.run_all` (from supplementary/) re-runs every TESTS.md run on the live page,
  validates each and compares it with expected.json: PASS / DRIFT / INVALID. Last run: all PASS, about 12 s.
- Page-change drill: 10 mutated copies of the page (new section, moved time, lost tooltip, empty page, ...);
  every failure is now either a clear error or a warning in the output (handoffs/b-drill.md).
- Document limits: check_limits.sh on every commit of the three graded files.
- Baseline (part 2; both kinds decided by M79, supplementary/module/baseline.py). Assignment baseline: the courses
  of our selection in code order, sections in page order, the first clash-free combination, no wishes. Required
  baseline: only what the student must take (retakes, own-year compulsory, elective quota), no wishes, code order,
  the first section without a clash and within the load cap. Both are scored with our lexicographic objective
  (floor, then ects, prefs, compact = days, idle hours) and judged by the independent validator.
- Gain over the assignment baseline: fewer idle hours in T3 (1 vs 2) and T5 (5 vs 9); it is valid in all 11 runs.
  Gain over the required baseline: more ECTS in T1, T5, T8 (29/28/29 vs 27: the cap drops a 6-ECTS course),
  fewer idle hours in T2, T4, T7c (2/1/2 vs 7/4/7), more courses in T7a/b (33/32 vs 30 ECTS: its first retake
  section blocks 2 courses), the wanted courses in T6 (no requirements, empty baseline). T3's required baseline
  places 1 course more but is INVALID (a Friday unavailable hour), T5's too (avoided instructor).
- No gain: in 9 of 11 runs (T1, T2, T4, T6, T7a-d, T8) the assignment baseline equals ours on every key.
  It reuses our course set, which the requirements and wishes already fix, and there the section choice changes
  neither days nor idle hours. Our gain is then in the course set (floor, cap, wishes), seen only against the
  required baseline. Per student: TESTS.md; from supplementary/: `python -m module.baseline --all tests_students`.

## Sources
- No code or text from before the assignment. Libraries: requests and beautifulsoup4 (PyPI), Python stdlib.
- The timetable page and its data belong to the department; we only read it.
- All code and text were written in this session by the members with the AI agents listed under AI use.

## After the class
- Added: the baseline comparison of part 2. M79 (member A) wrote supplementary/module/baseline.py with the a-solver
  and reviewer agents (started 2026-12-02 18:57; review in handoffs/review.md, "Part 2 baseline review"). After
  M79's push, M40 (member B) added the Baseline and Scores lines to TESTS.md, the baseline part of Checks, this
  section and the DECISIONS.md lines, with three worker agents (b-tests, b-validator, b-audit) and a lead session.
  Each member worked about 2 hours after the class (members' statement).
- Why not in the lab: the baseline is a part 2 requirement, given only at the end of the class, and part 2 step 1
  froze development.
- What changed: no module behaviour (parser, solver and validator untouched). New: the baseline module, its two
  baselines scored with our objective, and the comparison evidence in TESTS.md and Checks.

## Other topics
- Infeasible retakes: in 6 cases (e.g. 2nd year + Calculus II) a retake cannot fit next to the full own-year set;
  the module drops the own-year course whose loss costs least and says so.
- The page's own hard bands are not met by some cards; we treat bands as the timetable makers' rules, not the
  student's. Applied as hard rules they would leave 1st-year students no valid selection.
- Known limits: only codes shown in data-key are accepted (old 2021 codes on card faces are not mapped);
  graduate and `*` courses are offered to undergraduates only if named (extra or wanted courses).
- Who did what: M79 led the module (parser, solver, CLI); M40 led documents, validator, data audit and tests.
- The design keeps the core as plain Python functions so a web front end can call it later; the CLI is a wrapper.
- Figure for the presentation (described, not included): four weekly grids side by side, one per T7 run in
  "When the objective changes". Columns Mon-Fri, rows 09:00-21:00 in hours; each chosen meeting is a box with its
  code-section; boxes that differ from the default run are highlighted. Data: the four selection JSON files.
- Figure 2 (described): the agent setup as two columns (M40 left, M79 right), member on top, chief below, three
  workers at the bottom; the only link between columns is the repository box at the top (briefs, handoffs,
  contract, mailboxes). Data: supplementary/orchestration/README.md.
