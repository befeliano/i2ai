# Page analysis (pre-processing) — member B, 2026-12-02 13:15

Source: the live timetable page, downloaded once to a scratch folder (not committed; regenerable).
Page meta: `edusync:semester=2627S`, `edusync:schedule=1.1_beta`, generated 26.11.2026. Size ~700 KB,
of which ~470 KB is a base64 favicon/QR image. The page is static HTML + one inline script.

## 1. Where the knowledge sits
| What | Where in the HTML | Notes |
|---|---|---|
| One meeting of a section | `div.course-card` (78 of them) | all key facts are `data-*` attributes |
| Code + section (+ part) | `data-key` | `152112006-A`; `152112017-A-P1` / `-P2`; `*-A`, `*-*` |
| Year column | `data-sinif` | `1`..`4`, `YL` (master's), `Dk` (PhD) |
| Day | `data-orig-day` | Turkish day names: Pazartesi .. Cuma (no weekend) |
| Start, length | `data-orig-time`, `data-span` | whole hours; spans 2, 3 or 4 |
| Minute precision | `data-min-in`, `data-min-len` | only on `*-A`: starts 15:30, lasts 120 min |
| Instructor | `data-hoca`, `.c-inst` text | lower-cased in attr; `tbd` = not assigned (17) |
| External instructor | `data-hoca-ext="1"` | 15 meetings |
| Rotating instructors | `data-rotation-with` | 2 meetings (Formal Languages and Automata) |
| Elective group | `data-grup` | lower-cased with Turkish dotted-i artefacts (`tekni̇k`) |
| Room | `.c-room`, `data-orig-room` | 8 meetings have no room; one is online (ESUZEM) |
| Curriculum facts | tooltip `table.tooltip-table` | one block per template: `2024sablon`, `2021sablon` |
| per template | rows | Grup Türü (Zorunlu/Seçmeli), Grup, Yarıyıl, Kredi (2021 only), ECTS |
| Hours | tooltip row `T + U` | theory + lab hours |
| Elective group members | script `var SECMELI_GRUPLARI` | course codes per group, incl. courses not on page |
| Time rules | `div.time-overlay` | lunch, evening, `overlay-hard`, `overlay-soft` with `data-gc*` |

## 2. Time rules shown on the page
- HARD "Dean's decision (undergrad)": 16:00-18:00 on one day, target `lisans / all / all`.
- HARD "Friday prayer break": Friday 12:00-14:00, all.
- HARD "Department meeting": 09:00-12:00 on one day, department theory courses.
- SOFT "Department events": 12:00-13:00 on one day.
- Lunch (12-13) and evening (after 17/18) shading on every day.
These are rules the scheduler (a genetic algorithm) used to place sections. CORRECTED after b-audit
(handoffs/b-audit.md D2-D5): the page does NOT fully obey them. Dean's rule = Monday 16-18, yet 152112006-B
and 151012214-E overlap it; the Friday 09-12 department meeting overlaps 4 meetings; the soft Thursday 12-13
events slot overlaps 3. So "the cards already respect them" is not a valid reason to ignore them.

## 3. Counts
- 78 meetings, 55 distinct codes but 56 courses: code `*` is two courses (b-audit D1), 114 template blocks (59 in 2021, 55 in 2024).
- Meetings per column: 1st 21, 2nd 16, 3rd 15, 4th 13, master's 8, PhD 5.
- Days: Mon 12, Tue 15, Wed 24, Thu 18, Fri 9.
- Undergraduate compulsory courses mostly have two sections (A, B) at different times; electives one.

## 4. Spring-semester compulsory sets and clash-free combinations
Compulsory courses with Yarıyıl 2/4/6/8 in a template; all section combinations enumerated, a pair clashes
when same day and time intervals overlap.
| Semester | Courses | Combinations | Clash-free |
|---|---|---|---|
| 2 (1st yr) | 9-10 | 128 | 8 |
| 4 (2nd yr) | 9 | 256 | 16 |
| 6 (3rd yr) | 7 | 32 | 24 |
| 8 (4th yr) | 0 | 1 | 1 (electives only) |
Caveat: the 2024 set for semester 2 counts both Turkish II and its "special" section; they fill the same
requirement group, so a real student takes one of them. Same for Atatürk's Principles II and its special
section (listed with Yarıyıl 4 but in the 1st-year column).

## 5. Retake stress test (2024 template, one failed compulsory course from a lower semester)
No clash-free selection that also keeps every own-year compulsory course exists for:
- 2nd yr + Computer Programming Lab; 2nd yr + Calculus II
- 3rd yr + Formal Languages and Automata; 3rd yr + Object Oriented Programming II
- 3rd yr + Computer Programming Lab; 3rd yr + Calculus II
So "a single retake must always be placed" forces the module to give up or postpone an own-year course in
these cases. Which one gives way is an objective decision (open_questions.md Q8).

## 6. Pitfalls for the parser
- Split sections: Calculus II section A = meetings P1 and P2; both must be taken together.
- Code `*` is TWO courses: `*-A` Social Elective II (1st yr) and `*-*` Rectorate Non-Field Elective II
  (3rd yr); no tooltip curriculum data. Keying on code alone merges them (corrected after b-audit D1).
- Same requirement, different codes: Turkish II vs special Turkish II; Atatürk II vs its special section.
- Courses in only one template (e.g. Design Processes only 2024, Mobile Programming only 2021).
- A course listed in a semester that is not a spring semester (Design Processes, Yarıyıl 5).
- Requirement group names differ in spelling between templates ("LINEAR ALGEBRA" / "LİNEER CEBİR").
- HTML entities (`&amp;`), Turkish casing (`İ`.lower() gives `i̇` with a combining dot).
- Card order in the HTML is by column, not by time; time must come from attributes, not position.
