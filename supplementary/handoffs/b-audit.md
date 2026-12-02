# b-audit handoff — 2026-12-02 13:55
Status: done for tasks 1–3; one CONFLICT between members needs resolving (see first section)

RESOLVED 14:00 (b-answers.md): page bands are not student constraints; M40's 13:48 answer withdrawn;
questions 7–9 moot; Q3 only data-key codes; Q4 off-term electives allowed; Q5 grad/`*` only via
extra_courses. Audit closed 14:03; this pane continues as b-tool (supplementary/handoffs/b-tool.md).

## CONFLICT for chief-b / both members (13:55) — resolved, see above
DECISIONS.md 13:39 and 13:44 (M79): page overlays are ignored for students; CONTRACT v1.1 says
`blocked` is informational only. M40 told b-audit at 13:48: red-striped HARD bands are hard for
1st–4th-year students. These cannot both hold. The solver and validator will judge differently.
Members must pick one; the effect of M40's version is quantified below ("Effect of the 13:48 decision").

## Task 2: a-parser output vs my reading (13:55) — 0 mismatches
Page unchanged between my fetch and the parser's run (same md5 1fb11058c724c27be60df3f7a2ba0c72).
Compared per meeting key (78): id (incl. `*@1`, `*@3`), code, year, name, section, day, start, end (minutes,
incl. `*-A` 15:30–17:30), room, TBD/external/rotation flags, instructor text, every tooltip field per
template (type, group, semester, credit, ects, theory, practice), elective-group presence. Course level:
no duplicate ids or sections. `elective_group_members` = page `SECMELI_GRUPLARI` (6 groups, same members).
`blocked`: 14 bands, same days/times as my reading (D4, D5). Comparator written without reading parser code.
```
$ cd supplementary && ../.venv/Scripts/python -m module.parser <URL> --out data/raw/audit/parser_out.json
$ python -I supplementary/data/raw/audit/audit_compare.py supplementary/data/raw/audit/audit_cards.json \
    supplementary/data/raw/audit/parser_out.json
parser: courses 56 | sections 76 | meetings 78 | groups 6 | blocked Counter({'lunch': 5, 'evening': 5,
  'hard': 3, 'soft': 1})
mine:   cards 78 | ids 56 | sections 76
issues: 0
```
Comparator self-test (3 planted faults: one start +30 min, one meeting removed, one 2024 ECTS = 99):
```
$ python -I .../audit_compare.py .../audit_cards.json .../parser_mutated.json
issues: 4
   152112020-A: on page, missing in parser output
   152112006-A: start parser=630 page=600
   152112006-A: 2024.ects parser=99 page=2
   152112006-B: 2024.ects parser=99 page=2
```
Minor (for a-parser, not a mismatch): `datetime.utcnow()` DeprecationWarning at module/parser.py:301.
Not checked: old→new code aliases (A1) are not in contract v1.1, so not compared.

Done:
- Live page fetched to `supplementary/data/raw/page_audit.html` (git-ignored, 697301 bytes, HTTP 200).
- Independent reader `supplementary/data/raw/audit/audit_read.py` (stdlib `html.parser`, no bs4; git-ignored).
  It reads every card twice: from `data-*` attributes and from what a human sees (grid row/column mapped
  through the `time-label` and `day-label` cells, visible day+time text, visible code, room, instructor),
  and lists every disagreement. Output of my reading: `supplementary/data/raw/audit/audit_cards.json`.
- Recount of compulsory sets, clash-free combinations and the retake stress test with my own interval code
  (minutes, half-open intervals, P1+P2 as one section).

Claim (task 1): page_analysis.md facts re-derived; 5 disagreements, 4 additions (below). All counts
of §3–§5 match exactly except the course-code count.

## Matches (my value = page_analysis.md)
78 cards, 78 unique keys; per column 21/16/15/13/YL 8/Dk 5; per day 12/15/24/18/9; spans {2:22, 3:52, 4:4};
114 template blocks (2021: 59, 2024: 55); tbd 17; external 15; rotation 2 (152114012-A/B); 8 without room,
1 online (ESUZEM); minute card only `*-A` (Fri 15:30, 120 min); clash-free table: sem 2 = 128/8,
sem 4 = 256/16, sem 6 = 32/24, sem 8 = 1/1 (identical for both templates); retake cases: the same 6
(identical for 2021 and 2024). Attribute reading = visible reading = grid position for day, start, length
and room on all 78 cards (0 issues); instructor attribute = lower-cased visible name on all non-TBD cards.

## Disagreements with page_analysis.md
D1. Course codes: 55 distinct codes, not 56. 56 is the number of distinct `data-ders` (code + name).
    The difference is code `*`, which is TWO different courses: `*-A` = Social Elective II (1st-year column)
    and `*-*` = Rectorate Non-Field Elective II (3rd-year column). page_analysis §6 calls `*` one course
    with sections A and `*`; that is wrong. A parser keyed on code alone merges them.
D2. "The page already obeys the time rules" (§2) is false for the HARD Dean's rule (Mon 16:00–18:00,
    target `lisans / all / all`): 152112006-B (Physics II Lab, Mon 15–17) and 151012214-E (Turkish II,
    Mon 17–19) overlap it. Possible reading: university-wide 151… courses are out of scope, but
    152112006 is a department course.
D3. HARD "Department meeting" Fri 09:00–12:00 (`all / bolum_ici / teori`): 4 meetings fall in it:
    152112005-A Physics II, 152112019-B Linear Algebra (external instructor), `*-*`, 503002512-A (YL,
    external). Whether this is a violation depends on what `bolum_ici`/`teori` cover; the page does not say.
D4. Evening shading starts at 17:00 on every day (not "17/18"); only its length differs (Mon 2 h,
    Tue 3, Wed 4, Thu 4, Fri 1, ending with the day's grid). 12 meetings end after 17:00.
D5. The rules' days are concrete, not "one day": Dean's = Monday, Department meeting = Friday,
    Department events (SOFT) = Thursday 12–13 (3 meetings overlap it: 152112017-B-P2, 152112011-B,
    152118033-A). Lunch 12–13 is used by 10 meetings (Wed 5, Thu 3, Tue 2).

## Additions (not in page_analysis.md; parser and REPORT "Data" need them)
A1. Visible code shows an OLD code next to the new one on 9 cards (5 courses): 152112016→152112020 (Computer
    Programming), 151512182→151012214 (Turkish II), 152114022→152114024 (Occ. Health & Safety II),
    152112009→152112019 (Linear Algebra), 152114013→152114023 (OOP II). Only the new code is in `data-key`.
    A student who failed the old code needs this mapping.
A2. Visible code also carries elective tags: `(TS1)`, `(TS2)`, `(TSA-21)`, `(TSB-21/TS2)`, `(TOS-21)` …
    on 14 cards; the `-21` groups are 2021-template groups, the numbered ones 2024. A parser reading
    `.c-code` text instead of `data-key` gets dirty codes on 23 cards (A1 + A2).
A3. `data-grup` may hold two groups joined by a space ("tekni̇k seçmeli̇ b tekni̇k seçmeli̇ 2"), 4 cards.
    Splitting on spaces is wrong; match against the `SECMELI_GRUPLARI` keys instead. Every grouped card's
    code is in the matching `SECMELI_GRUPLARI` list (checked). 6 groups; on-page members: TS1 1, TSC 3,
    TSB 3, TS2 5, TSA 3, non-technical 3.
A4. 15 meetings have no curriculum tooltip: all 13 YL/Dk meetings plus both `*` courses. Electives with
    Yarıyıl 7 appear on this spring page (152117135 in 2024; 152117111, 152117130 in 2021), besides
    Design Processes (Yarıyıl 5, compulsory in 2024).

Evidence (run from repo root):
```
$ python -I supplementary/data/raw/audit/audit_read.py supplementary/data/raw/page_audit.html
cards 78 | distinct keys 78 | codes 55
per sinif {'1': 21, '2': 16, '3': 15, '4': 13, 'YL': 8, 'Dk': 5}
per day {'Pazartesi': 12, 'Salı': 15, 'Çarşamba': 24, 'Perşembe': 18, 'Cuma': 9}
span {2: 22, 3: 52, 4: 4} | minute cards ['*-A']
tbd 17 | ext 15 | rotation ['152114012-A', '152114012-B']
template blocks {'2024sablon': 55, '2021sablon': 59} total 114
   Pazartesi 16 span 2 Dekanlık Kararı (Lisans) | 16:00–18:00 | lisans / all / all
   Perşembe 12 span 1 Bölüm Etkinlikleri | 12:00–13:00 | all / bolum_ici / teori
   Cuma 12 span 2 Cuma Namazı Arası | 12:00–14:00 | all / all / all
   Cuma 9 span 3 Bölüm Toplantısı | 09:00–12:00 | all / bolum_ici / teori
cross-check issues: 23        (all 23 are "visible code" differences = A1 + A2; no day/time/room issue)
data-ders 56 / codes 55; '*': {'* sosyal seçmeli̇ ii', '* rektörlük alan dişi seçmeli̇ ii'}
combinations (tpl, sem) -> (courses, combos, clash-free):
  2024: 2 (10,128,8)  4 (9,256,16)  6 (7,32,24)  8 (0,1,1);  2021: 2 (9,128,8)  4 (9,256,16)  6 (7,32,24)
retake -> 0 clash-free (both templates): sem4+152112011, sem4+152112017, sem6+152112011, sem6+152112017,
  sem6+152114012, sem6+152114023
Mon16-18 undergrad: ['152112006-B', '151012214-E']     Fri12-14 any: []
Fri9-12 any: 152112005-A, 152112019-B, *-*, 503002512-A
```
(The combination, retake and rule checks are inline `python -I -` snippets over audit_cards.json;
I can save them as files if the member wants them re-runnable.)

Open questions for the member (M40) — new ones only; Q1–Q16 in open_questions.md stay as they are:
1. (decided 13:44, see below)
2. (decided 13:48: HARD bands are hard for 1st–4th year, see below)
7. Department meeting band scope: V1 all undergrad meetings; V2 not external-instructor meetings;
   V3 only named in-department instructors. Also: is the fixed `*-*` block exempt?
8. Grey-striped lunch (12–13) and evening (from 17:00) bands: a) not constraints; b) soft preference;
   c) hard like the red bands. 10 meetings use lunch, 12 end after 17:00, so (c) removes many sections.
9. Which course gives way when Physics II and Linear Algebra clash (1st year): ties to Q1/Q8.
3. Old/new code mapping (A1): a) parse it from `.c-code` text and accept old codes in student input;
   b) ignore it and accept only `data-key` codes. (a) helps 2021 students with retakes.
4. Yarıyıl-7/5 courses on a spring page (A4): related to Q11 — allow as electives or not.
5. Graduate/`*` courses without curriculum data: a) never selectable for undergrads; b) only if named by
   the student (fits Q10 "ranked low").
6. Load cap / elective counts: already Q7 and Q16; the page gives ECTS per template and T+U hours, so a
   cap in ECTS or in weekly hours is computable either way.

Decisions taken:
- 2026-12-02 13:44 | M40: the two `*` courses are electives of the 2024 curriculum (red card bar #800000,
  same colour as the `2024sablon` tooltip heading). Their actual course choice is made through a separate
  list we do not have. The module treats them as fixed Friday time blocks: `*-A` Fri 15:30–17:30
  (Social Elective II) and `*-*` Fri 09:00–12:00 (Rectorate Non-Field Elective II). Checked on the page:
  both cards have day Cuma, red bar; `*-A` has data-min-in 30 / data-min-len 120, `*-*` starts 9, span 3.
- 2026-12-02 13:48 | M40: the red-striped HARD bands (`.overlay-hard`) are hard constraints for 1st–4th-year
  students: a meeting that overlaps one cannot be selected; if a course then cannot be taken, it is not
  taken. Graduate (YL/Dk) courses are not bound (the Dean's band targets `lisans`). Page check: the band's
  CSS is `grid-column: 2 / -1` (it covers every year column), red diagonal stripes; lunch/evening bands
  have grey stripes, the SOFT band is flat green with dashed borders.

## Effect of the 13:48 decision (evidence)
Undergraduate meetings inside a HARD band: 152112006-B (Dean, Mon), 151012214-E (Dean, Mon),
152112005-A, 152112019-B, `*-*` (Department meeting, Fri 09–12). Friday prayer band: none.
1st-year compulsory set (Yarıyıl 2) then:
- Turkish II 151012214 has no section left (E was its only one). 2024 students still have the special
  Turkish II 151012213 (Wed 19–21, same requirement group); 2021 students cannot take Turkish II.
- Physics II keeps only B (Thu 14–17), Linear Algebra keeps only A (Thu 14–17): they clash, so a
  1st-year student can take at most one of them. Clash-free full sets: 0 (was 8).
2nd- and 3rd-year sets are not affected (16 and 24 clash-free, as before).
Open point, see question 7: the Department meeting band targets `all / bolum_ici / teori`; the page
legend uses "Bölüm İçi / Dış Bölüm / TBD" for INSTRUCTOR type, so the band may mean "theory courses of
in-department instructors" (they are in the meeting). Clash-free 1st-year sets per reading:
V1 band blocks every undergrad meeting -> 0; V2 only non-external meetings (Linear Algebra B, external,
stays) -> 2; V3 only named in-department instructors (TBD not blocked) -> 4.
Conflict with the 13:44 decision: `*-*` (fixed Friday block) lies inside the Department meeting band
(V1/V2 block it, V3 does not).

Next: wait for the members to settle the overlay CONFLICT and questions 3–9; re-run audit_compare.py
whenever the parser or the contract changes.
