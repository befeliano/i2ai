# a-cli handoff — 2026-12-02
Status: done
Done: module/cli.py, examples/profile_example.json, README_RUN.md (requirements.txt unchanged).
Claim: `python -m module.cli --profile examples/profile_example.json` (run in supplementary/) fetches the live
page with the real parser, solves with the real solver, prints course list + weekly timetable + not placed +
score; `--json` / `--out FILE` give the contract section 3 JSON. Profile is validated in cli.py (unknown
fields, types, year, curriculum, day names, HH:MM, start<end, elective counts); codes in retakes /
want_courses / extra_courses and elective group names are checked against the page.
Exit codes: 2 bad input / unknown code or group, 3 page unreachable, 4 infeasible (solver feasible=false or
ValueError), 1 internal (`--debug` shows traceback).

## Evidence (live page, .venv Python 3.9.6)
```
$ python -m module.cli --profile examples/profile_example.json
Source : https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html
Student: year 2, curriculum 2024 | objective: ects > prefs > compact

Selected courses (7)
  Code        Sec  ECTS  Name
  152112017   A       5  CALCULUS II  [retake]
  152114004   A       5  FUNDAMENTALS OF ELECTRONICS
  152114014   B       2  OBJECT ORIENTED PROGRAMMING II LAB.
  152114015   A       5  ALGORITHMS AND COMPLEXITY
  152114020   B       2  SAYISAL TASARIM LAB.
  152114021   A       4  PROBABILITY
  152114023   B       6  OBJECT ORIENTED PROGRAMMING II
  total              29

Weekly timetable
  Mon  13:00-16:00  152114015-A  ALGORITHMS AND COMPLEXITY
  Tue  09:00-12:00  152114004-A  FUNDAMENTALS OF ELECTRONICS
       13:00-15:00  152114020-B  SAYISAL TASARIM LAB.
       15:00-17:00  152114014-B  OBJECT ORIENTED PROGRAMMING II LAB.
  Wed  09:00-12:00  152114021-A  PROBABILITY
       13:00-15:00  152112017-A  CALCULUS II
  Thu  09:00-11:00  152112017-A  CALCULUS II
       13:00-16:00  152114023-B  OBJECT ORIENTED PROGRAMMING II
  Fri  -

Not placed (3)
  152114024   152114024-A: avoided instructor; 152114024-B: avoided instructor
  152114012   152114012-A clashes with 152114023-B (Thu 13:00-16:00); 152114012-B clashes with retake 152112017-A (Thu 09:00-11:00)
  Teknik Olmayan Seçmeli elective group: 0 of 1 placed (152116029: 152116029-A clashes with retake 152112017-A (Thu 09:00-11:00); 152118658: 152118658-A clashes with 152114021-A (Wed 09:00-12:00))

Score: placed=7, ects=29, prefs=0, days=4, gaps=4.0
exit=0
```
```
$ python -m module.cli --profile examples/profile_example.json --url https://savasokyay.github.io/nope/x.html
error: page: cannot read timetable from https://savasokyay.github.io/nope/x.html (HTTPError: 404 Client Error: ...)
exit=3
$ python -m module.cli --profile <retakes ["152199999"]>
error: profile: 'retakes' has unknown course code 152199999 (not on the timetable page)
exit=2
$ <profile with day "Cuma">  -> error: profile: unavailable[0].day must be one of Mon Tue Wed Thu Fri, got "Cuma"  exit=2
$ <start "13:0">             -> error: profile: unavailable[0].start must be HH:MM (24h), got "13:0"  exit=2
$ --objective ects,foo       -> error: --objective: unknown term 'foo' (allowed: ects, prefs, compact)  exit=2
$ <unknown field "electiv">  -> error: profile: unknown field(s) electiv (allowed: ...)  exit=2
$ <feasible=false (stub)>    -> error: no valid selection for this profile (152114999: stub reason)  exit=4
```
Infeasible path tested with a stub harness only (data/raw/stub_run.py, git-ignored scratch).
`--objective prefs,compact,ects` gives the same 7 courses for this example (it has no want_* prefs), so the
"objective changes" demo needs a profile with want_courses/want_instructors.

## Open questions for the member
1. exclude codes not on the page: now a stderr note, not an error (passed courses may not be offered).
   Options: (a) keep note, (b) make it an error.
2. avoid_courses accepts a code or a name substring (as the solver treats it), so it is not code-checked.
3. Example avoided instructor is a real page name substring; fine for REPORT "Input"? Options: keep / use "TBD".
4. gpa field (M40 asks contract v1.1 `"gpa": float | null`, cap 30 / 45 if gpa >= 3.00). If added: CLI checks
   number or null, 0.00-4.00, else exit 2. Options: add / do not add. Sent to chief-a 2026-12-02 (items 1, 3, 4).

## Decisions taken
2026-12-02 | M79 | exclude codes not on the page: stderr note, run continues (1a)
2026-12-02 | M79 | example uses a placeholder instructor name, not a real surname (2b)
2026-12-02 | M79 | add optional gpa (0.00-4.00 or null); CLI validates it and prints the applied cap (3a)
13:50 | M79 | one JSON profile file; stdout table + JSON via --json/--out; --objective ects,prefs,compact;
  one-line errors with non-zero exit (page unreachable, bad field/unknown code, infeasible).

## Update 2026-12-02 (M79 answers via chief-a)
Done: gpa in profile (number 0.00-4.00 or null/absent, else exit 2); header prints gpa and ECTS cap (30; 45 if
gpa >= 3.00); example gpa 2.75 and placeholder instructor "Example Instructor"; README_RUN.md updated.
Evidence: example header "gpa 2.75, ECTS cap 30" exit 0; gpa 3.5 -> cap 45; gpa "3.2"/4.5/-1/true -> exit 2;
exclude ["152199999"] -> stderr note, exit 0.
Open (a-solver): example now gives 33 ECTS > cap 30 until the solver enforces the cap; also check 151014212
(ÖZEL) for "equivalent courses not doubled".

## Update 2026-12-02 (curriculum default, DECISIONS 14:03)
Done: curriculum optional, default "2024"; given values still checked ("2024"/"2021"). README_RUN.md updated.
Evidence: example -> "Score: placed=8, ects=30, load=30, load_cap=30, ..." exit 0 (cap now enforced by solver);
no curriculum -> curriculum 2024, exit 0; "2023"/true/null -> exit 2; no year -> exit 2.

## Next
Example for the objective-change demo (profile with want_courses) if M79 wants it.

## Fresh install test — 2026-12-02
Clone of the pushed repo (commit 0b302b6) in /private/tmp/claude-501/fresh-i2ai, system /usr/bin/python3 3.9.6,
README_RUN.md followed literally. Every step exit 0:
```
$ python3 -m venv .venv                      -> exit=0
$ source .venv/bin/activate; which python    -> <clone>/.venv/bin/python (3.9.6)
$ pip install -r supplementary/requirements.txt
  Successfully installed beautifulsoup4-4.15.0 certifi-2026.11.20 charset-normalizer-3.5.3 idna-3.20
  requests-2.32.5 soupsieve-2.8.4 typing-extensions-4.16.0 urllib3-2.6.3   (+ pip upgrade warning) exit=0
$ cd supplementary
$ python -m module.cli --profile examples/profile_example.json
  Student: year 2, curriculum 2024, gpa 2.75, ECTS cap 30 | objective: ects > prefs > compact
  8 courses, total 30; Score: placed=8, ects=30, load=30, load_cap=30, prefs=0, days=4, gaps=2.0   exit=0
$ ... profile_example.json --objective prefs,ects,compact      -> same 8 courses, same score   exit=0
$ python -m module.cli --profile examples/profile_objective_demo.json
  gpa 3.20, ECTS cap 45; 9 courses incl. 152114023-B; Score: ects=33, load_cap=45, prefs=0     exit=0
$ ... profile_objective_demo.json --objective prefs,ects,compact
  9 courses, 152114012-A replaces 152114023-B; Score: ects=32, prefs=1                         exit=0
```
README problems found and fixed in README_RUN.md:
1. No step to get the project; "repository root" undefined -> unzip/clone, root = folder with supplementary/.
2. Objective demo used profile_example.json, which gives the same result in both orders (no wants) ->
   now uses profile_objective_demo.json and says what changes; profile_example's non-effect explained.
3. Windows: `python3` may be missing, PowerShell activation differs -> `py -m venv`, Activate.ps1 added.
4. pip upgrade warning not explained; re-activation in a new terminal not said -> one line each.
5. One line was 159 chars (> 120 rule) -> wrapped. Sample-output path made explicit (supplementary/...).
