# a-report-audit — read-only audit of REPORT.md (a-parser, 2026-12-02)
Scope: sections Problem design, Questions, Project structure, Functions, Input, Data, How to run it, Checks
(REPORT.md lines 26-154), plus the Objective / When the objective changes numbers they depend on.
Checked against supplementary/module/, contracts/CONTRACT.md, examples/, README_RUN.md and live runs.
REPORT.md was not edited. All commands were run from supplementary/ with ../.venv/bin/python -W ignore.

OK (no change needed): 29-36, 39-45, 49-52, 54-62, 68-70, 73-79, 82-90, 103-114, 117-129, 132-140, 144-154.
Evidence for the OK numbers:
- `module.parser <URL> --summary` -> `courses (ids): 56  distinct codes: 55  sections: 76  meetings: 78`;
  blocked 14 (evening=5, hard=3, lunch=5, soft=1); only non-whole-hour start *-A Fri 15:30.
- Mon 16-18 hard band "Dekanlık Kararı (Lisans)": 152112006-B 15:00-17:00 and 151012214-E 17:00-19:00 overlap it.
- T7 runs (`module.cli --profile T7 [--objective ...] --json`; no-gpa = T7 with gpa removed), all exit 0:
  ects,prefs,compact gpa 3.2 -> ects 33, prefs 0, days 4, gaps 5, cap 45 (+152114023-B, 152114015-A, 151014212-A)
  prefs,ects,compact gpa 3.2 -> ects 32, prefs 1, days 4, gaps 5 (152114012-A instead of 152114023-B)
  ects,prefs,compact no gpa  -> ects 30, prefs 1, days 4, gaps 2, cap 30 (+152114012-A, 152114015-A)
  compact,ects,prefs no gpa  -> ects 28, prefs 0, days 3 (Tue/Wed/Thu, Monday free), gaps 5
  152114012 is 5 ECTS, 152114023 is 6 ECTS; 152114012-A and 152114023-B are both Thu 13:00-16:00.
  `validator/validate.py` on all 4 selections -> "valid": true, violations [].
- `module.cli --profile examples/profile_example.json` -> exit 0, header "gpa 2.75, ECTS cap 30", total 30.
- Function names exist: parser.fetch/parse_html/parse, solver.build_model/search/solve, cli.run/validate_profile,
  validator page_reader.load, checks.validate (grep "^def"). Solver selection schema_version is "1.2".
- CLI exit codes 2/3/4/1/0 are in cli.py (EXIT_INPUT, EXIT_PAGE, EXIT_INFEASIBLE = 2, 3, 4).

Issues:
1. REPORT line 53 | `tool/  interactive student tool (asks in Turkish ...)` | no such folder:
   `ls supplementary/tool` -> "No such file or directory" (no unpushed copy seen here) | if not yet built, delete
   the line; if member B has it locally, push it before the report is final.
2. REPORT line 147 | "Self-test: 21 hand-made cases, 0 failed." | `validator/selftest.py` -> 27 PASS lines
   (24 cases + 3 "fn:" API cases), "0 failed" | replacement:
   `  courses not doubled. Self-test: 27 cases (24 hand-made + 3 function-level), 0 failed.`
   (also line 16 in AI use: "21-case self-test" -> "27-case self-test").
3. REPORT line 72 | `solver.search(slots, caps, objective) | slots, cap, order` | real signature
   `search(slots, caps, objective, floor=True, prune=True, cap=None)`; `caps` = picks per elective group,
   `cap` = ECTS load cap | replacement:
   `| solver.search(slots, caps, objective, cap) | slots, elective counts, order, load cap | best combination |`
   `exhaustive search with pruning |`  (one row; keep under 120 chars when joined)
4. REPORT lines 94-95 | "Ties: fewest meetings after 17:00, then course code." | solver._key adds a criterion
   after the objective: fewer graduate courses for an undergraduate (`k.append(low)`); then the tie-break is
   meetings ending after 17:00 (EVENING = 17*60, `m["end"] > EVENING`), then (code, section) | replacement:
   `(fewest campus days, then fewest idle hours). Then fewest graduate courses for an undergraduate;`
   `ties: fewest meetings running past 17:00, then course code and section.`
5. REPORT line 71 (minor) | build_model output "slots of candidate sections" | returns a dict:
   slots, caps (elective counts), cap (load cap), notes, errors, not_placed | replacement output cell:
   `slots, elective counts, load cap, notes`
6. REPORT line 91 (minor) | options listed: --url, --objective | cli also has --json, --out FILE, --debug
   (cli.py:260-266; README_RUN.md) | replacement:
   `Command-line options: --url (timetable link), --objective (order), --json, --out FILE, --debug.`
7. REPORT line 141 (minor) | exit 1 internal error | cli.py:280 maps a failed parser/solver import to exit 3,
   and Ctrl-C returns 130 | either keep the text (true for normal runs) or add `, 130 interrupted`;
   the import case is a code issue for a-cli, not a report issue.

Not a REPORT issue, for chief-a: CONTRACT.md section 3 example still shows selection `"schema_version": "1.0"`,
while solver.py writes "1.2" (REPORT line 153 says 1.2, which matches the code). I own the contract and can fix
the example if M79 agrees.
