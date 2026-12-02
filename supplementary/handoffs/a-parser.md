# a-parser handoff — 13:41
Status: done (pending answers to the open questions below)

Done:
- `supplementary/module/parser.py` — `parse(url) -> dict` (contract v1.0 section 1) and
  `python -m module.parser URL [--out FILE] [--summary]` (run from `supplementary/`). Python 3.9 compatible.
- `supplementary/data/raw/timetable.json` — real output from the live page (git-ignored), for a-solver.
- Scratch page copy used for exploration was deleted; the parser always fetches live.

How it reads the page:
- One `div.course-card` = one meeting. Facts from data-*: key, sinif, orig-day, orig-time, span,
  min-in / min-len, hoca-ext, rotation-with, grup. Text from the visible card / tooltip, NFC.
- Times: start = orig-time*60 (+ min-in), end = start + span*60 (or start + min-len). Cross-checked against
  the time printed on the card face; a mismatch prints a warning on stderr (none on the live page).
- Key `CODE-SEC[-Pn]`: Pn parts collapse into section SEC. Code `*` -> id `*@<year>` (`*@1`, `*@3`).
- Curricula from tooltip blocks `2024sablon` / `2021sablon`: type (Zorunlu->compulsory, Seçmeli->elective),
  group, semester, credit (null when absent, i.e. 2024), ects, theory/practice from the `T + U` row.
- Elective groups: names from SECMELI_DISPLAY with the "2024 · " prefix dropped, Turkish title case
  ("Teknik Seçmeli 1"); data-grup can hold two groups in one string and is split by matching known keys.
  Same names are the keys of `elective_group_members` (from SECMELI_GRUPLARI, incl. codes not on the page).
- Instructors: visible name (e.g. "Prof. Dr. METİN ÖZKAN"); TBD -> `instructors: []`, `instructor_tbd: true`.
  `rotation_with` = the other instructors named in data-rotation-with, mapped to visible names.
- `blocked`: all 14 overlays; day/time from the board's day/time labels, named ones use data-gctime.
  Extra field `target` on named overlays; kinds: hard, soft, lunch, evening.

Claim: the parser reads the live page into the contract shape; 78 meetings, 56 course ids (55 distinct codes,
`*` twice), 76 sections; every meeting has day/start/end (int minutes, end > start); no U+0307 left, all NFC;
data-grup groups equal SECMELI_GRUPLARI membership for every course on the page (checked, 0 differences).

Evidence:
```
$ cd supplementary && ../.venv/bin/python -W ignore -m module.parser \
    https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html --out data/raw/timetable.json --summary
courses (ids): 56   distinct codes: 55   sections: 76   meetings: 78
per year (courses/meetings): 1 12/21, 2 8/16, 3 10/15, 4 13/13, YL 8/8, Dk 5/5
per day (meetings): Mon 12, Tue 15, Wed 24, Thu 18, Fri 9
courses with elective_groups: 14; groups: Teknik Seçmeli 1 (17 listed), Teknik Seçmeli C (13 listed),
  Teknik Seçmeli B (10 listed), Teknik Seçmeli 2 (16 listed), Teknik Seçmeli A (59 listed),
  Teknik Olmayan Seçmeli (107 listed)
meetings: tbd 17, external 15, rotation 2, no room 8
courses per curriculum: 2021 37, 2024 33
non-whole-hour meetings: *-A
blocked: 14 (evening=5, hard=3, lunch=5, soft=1)
```
Spot checks (python one-liner over timetable.json):
```
calculus [('A', [('152112017-A-P1', 'Wed', 780, 900), ('152112017-A-P2', 'Thu', 540, 660)]),
          ('B', [('152112017-B-P1', 'Wed', 900, 1020), ('152112017-B-P2', 'Thu', 660, 780)])]
*@1 SOSYAL SEÇMELİ II A [('Fri', 930, 1050)]          <- 15:30-17:30 via data-min-in=30, data-min-len=120
*@3 REKTÖRLÜK ALAN DIŞI SEÇMELİ II * [('Fri', 540, 720)]
all have day/start/end: True
```
Counts match page_analysis.md (78 meetings; per column 21/16/15/13/8/5; per day 12/15/24/18/9; tbd 17,
external 15, rotation 2, no room 8; template blocks 59 x 2021 + 55 x 2024 cards -> 37 / 33 courses).

Open questions for the member (M79):
1. "56 codes" in page_analysis = 56 course ids; distinct codes are 55 (`*` appears in years 1 and 3).
   Options: (a) keep as is, report "56 courses / 55 codes" (recommended); (b) change the analysis wording.
2. Lunch/evening shading is in `blocked` (kinds `lunch`, `evening`) and named overlays carry an extra
   `target` field — both additive to contract v1.0. Options: (a) keep and note in CONTRACT as v1.1;
   (b) keep only hard/soft and drop `target` to match v1.0 exactly.
3. Elective group names drop the curriculum prefix ("Teknik Seçmeli 1", not "2024 · Teknik Seçmeli 1").
   Names are unique either way (1/2 = 2024, A/B/C/Teknik Olmayan = 2021). Options: (a) keep short names
   (matches contract example); (b) keep the prefix so the profile's `electives` key shows the curriculum.
4. `*` courses have no curricula (no tooltip data), so ECTS is unknown. Options: (a) leave `curricula: {}`
   and let the solver treat ECTS as 0/unknown; (b) a documented default per curriculum (needs a source).

Decisions taken: (given in the task brief, before work) | Python 3 + requests + BeautifulSoup over data-*
plus tooltip tables; live fetch every run; course -> section -> meetings with Pn collapsed; `*` -> `*@year`;
NFC visible text; min-in/min-len honoured; title-case group names; overlays -> `blocked` (informational).

Next: wait for answers to 1-4; adjust parser/contract wording if M79 picks a different option.

## Update — contract v1.2 (gpa), status: blocked on M79
Asked via chief-a (SendMessage to chief-a): Q1 field shape (rec. `"gpa": float|null`, 0.00-4.00),
Q2 cap rule as a note in CONTRACT.md (rec. yes), Q3 pass load cap + equivalence rule to a-solver (rec. both).
Draft ready (scratch, not in repo). contracts/ untouched until the answer.
Decisions taken: 2026-12-02 (via chief-a) | M79: Q1 a) "gpa": float|null 0.00-4.00 optional; Q2 a) cap rule
in CONTRACT.md; Q3 a) both rules to a-solver (sent by chief-a); no example file (a-cli owns examples/).
Done: CONTRACT.md -> v1.2 (header, gpa line, v1.2 note); parser.py SCHEMA_VERSION "1.2". Status: done.
Evidence: `../.venv/bin/python -W ignore -m module.parser <URL> --out data/raw/timetable.json --summary` ->
courses (ids): 56 distinct codes: 55 sections: 76 meetings: 78 (unchanged); schema_version in output: 1.2.
Fix (chief-a request, B audit): parser.py fetched_at uses datetime.now(timezone.utc), same "YYYY-MM-DDTHH:MM:SSZ"
format; CONTRACT.md has no line over 120 chars. Evidence: run with -W error::DeprecationWarning -> 56/55/76/78,
fetched_at 2026-12-02T11:01:15Z; `awk 'length>120' contracts/CONTRACT.md | wc -l` -> 0.
CONTRACT.md section 3 (chief-a request): selection example now matches the real solver output (schema 1.2, kind,
score courses/placed/ects/load/load_cap/prefs/days/gaps, top-level notes, load_cap, search). Evidence:
`module.cli --profile tests_students/T7_profile.json --json` -> keys schema_version objective selection
not_placed score feasible notes load_cap search; item keys code section name ects kind meetings.
## Update — contract v1.3 (b-drill A1, A2, A4; A5 unchanged by M79 decision)
Done: parser.py adds top-level `warnings` (A1 undergraduate course without curricula, `*` exempt; A4 different
P-part sets per course), raises ValueError("no course cards found on the page") on 0 cards (A2); summary and
stderr print warnings; SCHEMA_VERSION "1.3"; CONTRACT.md v1.3 note. Mutated copies in data/raw/ (git-ignored).
Evidence: live `module.parser URL --summary` -> 56/55/76/78, warnings: 0. parse_html on mutations:
mut_a1 (tooltips of 152114021 removed) -> "152114021 (year 2): no curriculum data on the page ..."; mut_a4
(152112017-B-P2 removed) -> "152112017: sections have different split parts (A: P1+P2; B: P1)"; mut_a2 (no cards)
-> ValueError; via cli on a local http server -> "page: cannot read timetable ... (ValueError: no course cards
found on the page)", exit 3. Open: A4 misses a one-section course with only P1 (no other section to compare).
A4b (M79 via chief-a: option b): warn when a section's parts are not P1..Pn with n >= 2. Evidence (parse_html):
mut_a4b_single (only 152112017-A-P1 left) -> "152112017-A: split parts not P1..Pn in sequence (P1)";
mut_a4b_gap (both sections only P2) -> one warning per section (P2); live page: 56/55/76/78, warnings: 0.
