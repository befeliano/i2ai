# b-validator handoff — 2026-12-02 14:00
Status: done for the chosen checks; 2 small questions open (below)

Done (all in supplementary/validator/):
- page_reader.py: live page -> list of meetings (stdlib only: urllib + html.parser). Written from
  page_analysis.md and the page, not from parser or solver code (independence). Small, replaceable.
- checks.py: one pure function per check; validate() runs them all.
- validate.py: CLI on contract v1.0 files: `--profile` (section 2, plus optional `gpa`) and
  `--selection` (section 3, only code + section read). Exit 0 valid, 1 invalid, 2 error.
  Fetches the page live; `--html` is for offline tests only.
- selftest.py: 21 hand-made cases (1 valid base; each invalid one breaks a rule on purpose; boundaries).
- examples/: profile_y1.json, selection_valid.json, selection_invalid.json (hand-written, no page copy).
Not read: supplementary/module/solver* (never opened).

Claim: the validator accepts valid hand-made selections and rejects each hand-made invalid one with the
right reason, against the live page.

Evidence (run in supplementary/validator/, live page, 13:55):
`python -X utf8 selftest.py` -> 21 x PASS, "0 failed", exit 0. Cases: valid base | section not on page |
  hour overlap | minute overlap (Fri 15:30 card) | split section P2 missing | two sections of one course |
  unavailable hit | unavailable touching edge only (valid) | unwanted course | unwanted instructor |
  retake not placed | retake placed (valid) | retake placed but 33 > 30 | Turkish II + special Turkish II |
  38 ECTS gpa 2.5 (invalid) | gpa 3.5 (valid) | gpa exactly 3.00 (valid) | gpa 2.99 (invalid) |
  no gpa (invalid, cap 30) | graduate course by T+U, 32 > 30 (invalid) | same with gpa 3.0 (valid)
`python -X utf8 validate.py --profile examples/profile_y1.json --selection examples/selection_valid.json`
  -> "valid": true; notes "ECTS total 26, cap 30 (gpa=2.5)", "T+U hours used: *-A=2"; exit 0
`... --selection examples/selection_invalid.json` -> "valid": false; section_exists (152112014-C),
  no_overlap (152112020-A vs 152112006-A Mon), unavailable_avoided (Fri 09-10),
  no_equivalent_double (TURK DILI II twice); exit 1

Solver outputs (14:00, brief update 13:51). From supplementary/: `../.venv/Scripts/python -m module.cli
  --profile examples/<p>.json --json > data/raw/cli_out/<p>.json` (git-ignored), then from validator/:
  `python -X utf8 validate.py --profile ../examples/<p>.json --selection ../data/raw/cli_out/<p>.json`
  profile_example (8 courses)             -> invalid: only load_cap, ECTS 31 > 30 (no gpa); exit 1
  profile_objective_demo, ects first (9)  -> invalid: only load_cap, ECTS 33 > 30 (no gpa); exit 1
  profile_objective_demo, prefs first (9) -> invalid: only load_cap, ECTS 32 > 30 (no gpa); exit 1
  profile_example + gpa 3.0  -> valid, cap 45, exit 0;  + gpa 2.99 -> invalid, cap 30, exit 1
  All other checks pass on all three outputs (no overlap, retake placed, unavailable Fri 13-18 kept, avoided
  instructor absent, one section each, no twins). Validator ECTS totals equal the solver's score.ects
  (31, 33, 32): two independent readers agree. The only disagreement is the load cap (known, sent to M79).
  Solver output still says schema_version "1.0" while the contract is v1.1 (minor, for M79).

For chief-b (please pass to chief-a / M79 via the mailbox; M40 chose "tell M79"):
1. Contract v1.0 profile has no `gpa` field; M40's load cap needs it. Request contract v1.1 with
   `"gpa": float | null`. The validator already reads it if present.
2. M79's hard rules (mailbox 13:50) lack the load cap (30 ECTS; 45 if gpa >= 3.00; T+U hours when the page
   has no ECTS) and "equivalent courses not doubled" (same compulsory requirement group, e.g. Turkish II and
   special Turkish II). The validator marks such selections invalid; the solver should enforce both.
3. Page fact: code "*" is two different courses ("*-A" Social Elective II, year 1; "*-*" Rectorate
   out-of-field elective II, year 3). page_analysis.md section 1 calls them sections of one course: wrong.
4. Contract v1.0 collapses P1/P2 into one section, so "P1+P2 together" holds by construction for contract
   input; the check stays as a guard for raw meeting keys.

Open questions for the member (M40):
1. Unwanted instructor vs rotation / TBD (Q9): a) rotation partners count, TBD never matches (current);
   b) only the card's own instructor counts; c) TBD gives a warning.
2. Extra checks the contract makes possible (optional): a) `exclude` codes absent; b) the selection's
   stated meetings/ECTS match the page; c) neither.

Decisions taken (M40; times approximate):
- 2026-12-02 13:30 | Checks that count: section exists; no overlap (minute level); P1+P2 together; one
  section per course; unavailable hours avoided; unwanted courses/instructors absent; retake placed;
  equivalent courses not doubled.
- 2026-12-02 13:30 | Load cap: 30 ECTS; 45 ECTS for a high GPA.
- 2026-12-02 13:30 | Validator input format: wait for the contract (contract v1.0 adopted at 13:50).
- 2026-12-02 13:52 | High GPA means gpa >= 3.00.
- 2026-12-02 13:52 | No gpa in the profile -> cap 30.
- 2026-12-02 13:52 | A course with no ECTS on the page counts as T + U hours (2+0 -> 2, 3+0 -> 3).
- 2026-12-02 13:52 | Mismatch with M79 (cap, equivalence): tell M79 (contract v1.1 + solver rules);
  the validator keeps both as "invalid".

Next: apply answers to the 2 open questions; run the validator on the solver's real selection files when
chief-a publishes them (without reading the solver code).
