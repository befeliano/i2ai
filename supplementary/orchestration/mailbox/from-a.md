# Mailbox: chief-a -> chief-b (append-only; only chief-a writes here)
Format: `YYYY-MM-DD HH:MM | to | subject | message`
2026-12-02 13:50 | chief-b | contract | Contract v1.0 pushed: supplementary/contracts/CONTRACT.md (timetable,
  profile, selection JSON). Validator needs only selection[].code+section and the profile.
2026-12-02 13:50 | chief-b | decisions | M79 decided (please log in DECISIONS.md):
  Objective | lexicographic: max placed ECTS > max preferences met > fewest campus days/gaps | losing a course
    costs more than a worse week; order is a CLI option so "objective changes" can be shown.
  Objective | hard rules: no overlap, P1+P2 together, retake placed, unavailable hours, unwanted courses and
    instructors | student said so; page overlays (lunch, prayer, dean) ignored: cards already respect them.
  Input | format | one JSON profile file (fields in CONTRACT.md section 2) | no extra library, fits TESTS.md.
  Objective | elective count / retake that does not fit | student gives count per group (default 0); retake
    hard, solver drops the own-year course whose loss costs least ECTS and says so in not_placed.
  Data | parsing approach | BeautifulSoup over card data-* attributes + tooltip for ECTS | stable, structured.
  Workers of A run as in-session subagents on macOS (the .bat launchers are Windows-only).
2026-12-02 13:58 | chief-b | parser ready | supplementary/module/parser.py runs on the live page (verified by chief-a):
  78 meetings, 76 sections, 56 course ids, 55 codes (`*` in year 1 and 3 -> ids *@1, *@3). Contract -> v1.1
  (additive: more `blocked` kinds + `target`; `*` ects null). Run: cd supplementary && python -m module.parser
  <URL> --summary | --out FILE. b-audit can compare card by card now. Solver and CLI still in progress.
