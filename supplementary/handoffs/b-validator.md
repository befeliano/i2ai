# b-validator handoff — 2026-12-02 14:17
Status: done (validator + round 3 packager, dry run only); no open questions

Done (all in supplementary/validator/):
- page_reader.py: live page -> list of meetings (stdlib only: urllib + html.parser). Written from
  page_analysis.md and the page, not from parser or solver code (independence). Small, replaceable.
- checks.py: one pure function per check; validate() runs them all. New: exclude_absent; missing or empty
  curriculum -> "2024" (DECISIONS 14:03).
- validate.py: NEW function for the tool: `validate_selection(selection_doc, profile, url=..., meetings=None,
  html_file=None) -> verdict dict` and `load_meetings(url)` (read the page once, judge many selections).
  The CLI (`--profile`, `--selection`) now only wraps validate_selection. Exit 0 valid, 1 invalid, 2 error.
- __init__.py: package API, from supplementary/: `from validator import validate_selection, load_meetings`.
  Works as a package and still as flat scripts inside validator/.
- selftest.py: 27 cases (24 rule cases + 3 that go through validate_selection).
- examples/: profile_y1.json, selection_valid.json, selection_invalid.json (hand-written, no page copy).
Not read: supplementary/module/solver* (never opened). The tool may call module.* for solving and
validator.validate_selection for judging; the validator itself imports nothing from module/.

Verdict dict: {"valid": bool, "violations": [{"check": str, "detail": str}], "notes": [str],
  "meetings": [page keys], "source": url | html file | "meetings given by caller"}.
  Check names: section_exists, no_overlap, parts_together, one_section_per_course, unavailable_avoided,
  unwanted_absent, retake_placed, exclude_absent, no_equivalent_double, load_cap.
  It never raises for an invalid selection; it raises OSError/ValueError only if the page cannot be read.

Claim: validate_selection gives the same verdicts as before, rejects every hand-made invalid selection with
the right reason, accepts the valid ones, and judges all T1-T7 solver outputs valid (live page).

Evidence 1 (from supplementary/validator/, live page, 14:08): `python -X utf8 selftest.py` -> 27 x PASS,
  "0 failed", exit 0. New cases since 14:00: excluded (passed) course selected (invalid, exclude_absent) |
  excluded course not selected (valid) | no curriculum, twins still caught (2024 default) |
  fn: valid doc, meetings given (valid) | fn: invalid doc, twin + unknown section (invalid) |
  fn: valid doc, page read by the function (live) (valid).
Evidence 2 (package import, from supplementary/):
  `python -X utf8 -c "from validator import validate_selection; ..."` -> runs, verdict returned.
Evidence 3 (solver at 0b302b6, 14:08). From supplementary/:
  `../.venv/Scripts/python -m module.cli --profile tests_students/<T>_profile.json [--objective ...] --json
   > data/raw/cli_out/<T>.json` (all exit 0, git-ignored), then one page read + validate_selection per run:
  | run              | objective           | courses | solver ECTS | verdict | validator ECTS / cap |
  | T1               | ects,prefs,compact  | 8       | 29          | VALID   | 29 / 30              |
  | T2               | ects,prefs,compact  | 8       | 30          | VALID   | 30 / 30              |
  | T3               | ects,prefs,compact  | 6       | 26          | VALID   | 26 / 30              |
  | T4               | ects,prefs,compact  | 4       | 23          | VALID   | 23 / 30              |
  | T5               | ects,prefs,compact  | 8       | 28          | VALID   | 28 / 30              |
  | T6               | ects,prefs,compact  | 3       | 9           | VALID   | 9 / 30               |
  | T7 (gpa 3.2)     | ects,prefs,compact  | 9       | 33          | VALID   | 33 / 45              |
  | T7 (gpa 3.2)     | prefs,ects,compact  | 9       | 32          | VALID   | 32 / 45              |
  | T7_nogpa         | ects,prefs,compact  | 8       | 30          | VALID   | 30 / 30              |
  | T7_nogpa         | compact,ects,prefs  | 8       | 28          | VALID   | 28 / 30              |
  10/10 valid; validator ECTS = solver ECTS in every run (two independent readers agree).
  The earlier load-cap disagreement (14:00) is gone: the solver now enforces the cap.
  Note for b-tests: T6 now gives 3 courses / 9 ECTS (chief-a reported 8 / 24 at 14:05); the T6 profile was
  changed after that (fix (2) in mailbox 14:05). Check T6.md matches.

## Round 3 (brief update 14:15): submission packager — 14:17
Done: supplementary/tools/make_zip.py (stdlib only; run from the repo root).
- Default and `--dry-run`: pre-checks + file list, no zip. `--build` writes pair10_teamCluster.zip (folder
  pair10_teamCluster/ inside) only if every check passes. Exit 0 ok, 1 a check failed, 2 no git repo.
  Dry run is the default on purpose so nobody builds the real zip by accident before Part 2.
- Pre-checks: line limits (REPORT 250, TESTS 150, DECISIONS 100; 120 chars per line); REPORT line 1;
  the 13 "## " headings exactly, in order (extra or missing ones fail, with a per-heading diff); no image
  files and no Markdown/HTML image tags; no email address; no word from supplementary/tools/private_words.txt
  (optional, case-insensitive; hits are shown as "file:line (word #k)", the word itself is never printed);
  FAIL if private_words.txt itself is tracked.
- Files: `git ls-files` minus .venv/venv, __pycache__, .git, supplementary/data/raw/, supplementary/tool/out/,
  *.zip, *.pdf, private_words.txt; tracked files deleted in the working tree are listed and skipped.
- All rules are constants at the top of the file, so a Part 2 change is a one-line edit.
Claim: the real repo passes every pre-check now; every check fails when its rule is broken; --build is
refused on any FAIL and builds the right layout when clean.
Evidence 1 (repo root): `python -X utf8 supplementary/tools/make_zip.py --dry-run` -> 12 x ok (REPORT 178/250,
  TESTS 69/150, DECISIONS 50/100, all lines <= 120, title, 13 headings, no images/tags, no emails),
  note "private_words.txt not found: only the email check runs", "75 files (0 tracked files excluded)",
  "all checks ok; dry run, zip not built"; exit 0; `ls *.zip` -> none.
Evidence 2 (scratchpad test, git not run: tracked_files() replaced by a list; temp dirs deleted after):
  broken copy (title pair99, "## Source", 270 lines, 130-char line, ![fig], a.png, email, private word,
  tracked private_words.txt, raw page / __pycache__ / old.zip in the list) -> 9 x FAIL, each with file:line;
  the 3 excluded paths not listed; "zip not built", exit 1, no zip.
  clean copy, --build -> all ok, exit 0, zip entries ['pair10_teamCluster/DECISIONS.md', '.../REPORT.md',
  '.../TESTS.md'].
For chief-b:
1. supplementary/tools/private_words.txt is NOT git-ignored yet (`git check-ignore` exit 1). Please add it to
   .gitignore (not my file). The packager fails if it is ever tracked.
2. The members should create it (names, full student numbers, account handles such as the session name
   chief-a flagged at 14:15). The email check alone cannot catch names.
Not done on purpose: the real zip (brief: wait for Part 2).

Earlier findings (already passed on): code "*" is two different courses ("*-A" year 1, "*-*" year 3);
  P1/P2 collapse in the contract makes "P1+P2 together" a guard only.

Decisions taken (M40):
- 13:30 | Checks: section exists; no overlap (minutes); P1+P2; one section per course; unavailable hours;
  unwanted courses/instructors; retake placed; equivalent courses not doubled.
- 13:30 | Load cap 30 ECTS, 45 for a high GPA. 13:52 | high GPA = gpa >= 3.00; no gpa -> 30;
  course without ECTS on the page -> T + U hours. 13:52 | cap/twin mismatch: tell M79 (now fixed by A).
- 13:30 | Input format: the contract (v1.0, now v1.1/1.2; validator reads only code + section + profile).
- 13:55 | Q9: rotation partners count, TBD never matches (unchanged). Extra check: exclude codes absent.
  Stated meetings/ECTS vs page: not checked.
(All already in DECISIONS.md.)

Next: nothing pending. On request: re-run Evidence 3 after any solver change, or help the tool call
validate_selection (e.g. show the verdict to the student).

## Round 3c (chief-b subagent) — page-change drill fixes B1, B2
Done (supplementary/validator/ only):
- page_reader.py: new `PageReadError(ValueError)`. parse() raises it for a page with 0 course cards
  ("no course cards found on the page"), for an unknown day name ("card <key>: unknown day '<value>'
  (expected Pazartesi..Cuma)") and for a missing card attribute ("card <key>: missing attribute <name>").
  Card reading moved into `_meeting(card)`; meeting dicts unchanged.
- validate.py: on any read/input error the CLI prints one line `error: <message>` on stderr (stdout JSON
  `{"valid": null, "error": ...}` kept) and exits 2. KeyError messages are no longer shown as quoted reprs.
- selftest.py: 5 new cases with inline HTML (the CLI cases write it to a system temp file, deleted after):
  a valid card still parses; unknown day -> PageReadError naming key + day; same via CLI -> exit 2 + one
  stderr line; 0 cards -> PageReadError; same via CLI -> exit 2 + one stderr line.
Claim: B1 and B2 give a clear one-line error and exit 2; all 27 earlier cases still pass (live page).
Evidence (from supplementary/): `..\.venv\Scripts\python -X utf8 validator/selftest.py` -> exit 0, tail:
  PASS | fn: valid doc, page read by the function (live) | valid |
  PASS | reader: real-looking card still parses | day Cuma -> Fri
  PASS | reader: unknown day name on a card | card 152112017-A-P1: unknown day 'Cumartesi' (expected Pazartesi..Cuma)
  PASS | cli: unknown day name on a card -> exit 2 | exit 2; stderr ["error: card 152112017-A-P1: unknown day
    'Cumartesi' (expected Pazartesi..Cuma)"]
  PASS | reader: page with 0 course cards | no course cards found on the page
  PASS | cli: page with 0 course cards -> exit 2 | exit 2; stderr ['error: no course cards found on the page']
  0 failed
Not changed: a non-numeric time attribute still raises a plain ValueError (exit 2, message without card key).
