# b-drill handoff — 2026-12-02 14:19
Status: done (10 mutations + 2 extra variants, 3 odd interactive runs); nothing edited outside drill scratch

Done:
- Live page saved to `supplementary/data/raw/drill/page.html` (md5 1fb11058c724c27be60df3f7a2ba0c72, same as
  the 13:37 audit copy). Drill script `supplementary/data/raw/drill/drill.py` (git-ignored): builds
  `pages/m01..m10.html`, runs each through module (`parser.parse_html` + `solver.solve`), validator
  (`page_reader.parse` + `checks.validate`) and the tool (`python -m tool.ders_sec --profile ... --url`),
  the tool reaching the copies through a local http server on 127.0.0.1 (the tool's parser uses `requests`,
  which has no file:// support). Results in `drill/results.json`.
- Student for all cases: `examples/profile_example.json` (2nd year, 2024, gpa 2.75, retake Calculus II
  152112017, busy Fri 13–18, 1 non-technical elective). "Fresh" = validator judges the solver's selection
  on the changed page; "stale" = validator judges the baseline selection on the changed page.
Command: `cd supplementary && ../.venv/Scripts/python -W ignore data/raw/drill/drill.py`

Claim: the pipeline survives 8 of 10 changes with valid results; it stops with a clear message on 1
(unknown day) and reports "no courses" on 1 (empty body). Two changes are silent and could mislead a student
(m03 tooltip removed, m07 split part deleted), and the solver's reason text can be wrong (m01b).

## Results (baseline m00: 56 courses, 78 meetings, 8 courses selected, 30 ECTS, validator valid, tool exit 0)
Format: change -> module | validator | tool (exit) => verdict.
1  new section 152114023-C Fri 14-17 -> 79 meetings, C not chosen (busy Fri) | valid | Doğrulandı (0)
   => runs; reason text omits C (see 1b)
1b same, C Mon 09-12 (free) -> gpa 2.75: not chosen (cap 30); gpa 3.5: C chosen | valid both | -
   => works; the reason shown at gpa 2.75 is wrong
2  152114015-A moved Mon 13->14 -> same selection | fresh+stale valid | Doğrulandı (0) => ok
2b 152114015-A moved to Tue 09-12 -> picks 152114015-B | fresh valid, stale INVALID no_overlap | -
   => ok: the validator catches a selection made before the change
3  tooltip of 152114004-A removed -> course gone: not in selection, not_placed or notes | valid |
   Doğrulandı (0) => SILENT LOSS of a compulsory course
4  new code 152114099 (yr 2, compulsory sem 4, Fri 14-17) -> 57 courses; not_placed "in unavailable
   hours" | valid | Doğrulandı (0) => ok, clear
5  data-min-in 30 / len 150 on 152114021-A -> parser and validator both 570-720 | valid | Doğrulandı (0) => ok
6  card order shuffled (seed 1) -> identical selection | valid | Doğrulandı (0) => ok
7  card 152112017-B-P2 deleted -> B kept with P1 only, selection changes | fresh+stale valid |
   Doğrulandı (0) => runs; half of a split section vanished unnoticed
8  group "teknik olmayan seçmeli" renamed -> note "group not found", feasible | valid |
   "Hata: profil geçersiz ... grubu yok" (2) => module quiet, tool clear
9  <body> emptied -> 0 courses, no error, reason "retake 152112017 is not offered" | 0 meetings, no error,
   "retake not in selection" | "Hata: sayfada ders bulunamadı" (3) => tool clear; module/validator mislead
10 data-orig-day "Cumartesi" on 152114024-B -> ValueError: unknown day 'Cumartesi' on 152114024-B |
   KeyError: 'cumartesi' | "Hata: sayfa okunamadı (ValueError ...)" (3) => run stops; validator msg unclear

Evidence (drill.py output, shortened; full in results.json):
```
m03_no_tooltip  module: selection [151014212-A, 152112017-B, 152114014-A, 152114015-A, 152114020-A,
  152114021-A, 152114023-B, 152114024-B], not_placed [152114012, TEKNİK OLMAYAN SEÇMELİ], ects 28
  follow-up: parser curricula of 152114004 = {} ; '152114004' in json.dumps(result) -> False
m07_delete_card follow-up: calc sections [('A', ['152112017-A-P1', '152112017-A-P2']), ('B', ['152112017-B-P1'])]
m01b gpa 2.75: not_placed 152114023 "152114023-A clashes with retake 152112017-B (Thu 11:00-13:00);
  152114023-B clashes with 152114012-A (Thu 13:00 ..." (C fits Mon 09-12; real blocker is the 30 ECTS cap)
m01b gpa 3.5: selection includes 152114023-C, validator valid
m02b stale: False [no_overlap: 152114004-A Tue 09:00-12:00 overlaps 152114015-A 09:00-12:00]
m09 module: {"courses": 0, "meetings": 0, "feasible": false, "reason": "retake 152112017 is not offered ..."}
m09 validator: {"meetings": 0, "valid": false, "violations": ["retake_placed: retake course 152112017 ..."]}
m10 module: ValueError: unknown day 'Cumartesi' on 152114024-B | validator: KeyError: 'cumartesi'
```

## Issues for member A (chief-b forwards; module/ is M79's)
A1 (high) m03: a course whose tooltip disappears loses its curriculum data and silently leaves the student's
   compulsory set; nothing in not_placed or notes. Suggest: a note/warning for any undergraduate-column course
   with empty `curricula` (today only the two `*` courses legitimately have none).
A2 (medium) m09: `parse_html` returns 0 courses without error; the solver then says "retake … not offered".
   Suggest: parser raises (or solver reports) "no course cards found" when the page has 0 cards.
   (module.cli already checks this; the API does not.)
A3 (medium) m01b: `not_placed` reason names only clashing sections and omits a section that fits but is
   blocked by the load cap (and, in m01, sections in unavailable hours). Student sees a wrong cause.
A4 (low) m07: a split section with only one part (B-P1 without B-P2) is accepted silently. Suggest a note
   when sections of one course have different part sets.
A5 (design, low) m10: one bad card stops the whole run. Alternative: skip the card with a warning.
   Current fail-fast message is clear; this is a choice for M79, not a bug.
A6 (low) m08: renamed elective group only gives a note; feasible=true with the quota unmet (it is listed in
   not_placed). Acceptable; module.cli and the tool reject the profile anyway.

## Issues on member B's side (for chief-b)
B1 validator (m10): unknown day -> bare `KeyError: 'cumartesi'`; a message naming the card would help.
B2 validator (m09): an empty page gives 0 meetings and a verdict instead of a read error.
B3 tool (run 3 below): a 4th-year student with no electives gets 0 courses and "Doğrulandı" — correct but
   unhelpful; the tool should warn "no compulsory courses this term, choose electives". Brief forbids me to
   edit tool code in this round, so it is listed here.
B4 tool (run 2): a token with a bad format is reported first; an unknown 8-digit code in the same answer
   (15211201) is reported only after the next attempt. Minor.
B5 tool: `--url` needs http(s); a file:// path fails in the parser (requests). Fine for students; drills
   need the local server.

## Interactive tool runs with odd answers (piped stdin, answers echoed)
Run 1 — empty answers: `""`, `"   "`, `2`, then Enter for every question:
```
Sınıfınız (1-4, YL, Dk):
  ! Sınıf 1, 2, 3, 4, YL veya Dk olmalı.
Sınıfınız (1-4, YL, Dk):
  ! Sınıf 1, 2, 3, 4, YL veya Dk olmalı.
Sınıfınız (1-4, YL, Dk): 2
... (all defaults) ... Seçilen dersler (8) ... AKTS toplamı 29, yük 29 / üst sınır 30
Doğrulandı (... ECTS total 29, cap 30 (gpa=None); no gpa in the profile: cap 30)      exit=0
```
Run 2 — wrong codes: `3`, Enter, Enter, `15211201 152112017x`, `152112017`, Enter×3, `abc`, Enter, `1=x`,
Enter, `4`, Enter:
```
  ! Ders kodu rakamlardan oluşur (örn. 152112017): 152112017x
Özellikle istediğiniz dersler, kodlar (Enter = yok): abc
  ! Ders kodu rakamlardan oluşur (örn. 152112017): abc
  ! '1=x' anlaşılmadı. Örnek: 1=1, 4=2 (grup numarası = ders sayısı)
Seçiminiz (Enter = 1): 4
  ! 1, 2 veya 3 yazın (Enter = 1).
Seçilen dersler (7) ... 152112017   B        5  CALCULUS II [alttan]
Doğrulandı (... ECTS total 28, cap 30 (gpa=None); no gpa in the profile: cap 30)      exit=0
```
Run 3 — "Cum 18-13": `4`, `e`, `2,10`, Enter, Enter, `Cum 18-13`, `Cmt 9-12`, `Cum 25-26`,
`Cum 13-18, Çarşamba`, Enter×4:
```
Dolu olduğunuz saatler ...: Cum 18-13
  ! 'Cum 18-13': başlangıç bitişten önce olmalı.
Dolu olduğunuz saatler ...: Cmt 9-12
  ! 'Cmt 9-12' anlaşılmadı. Örnek: Cum 13-18, Pzt 9-12 (gün tek başına = bütün gün)
Dolu olduğunuz saatler ...: Cum 25-26
  ! 'Cum 25-26': saat 9, 13 veya 13:30 gibi yazılmalı.
Dolu olduğunuz saatler ...: Cum 13-18, Çarşamba
Öğrenci : 4. sınıf, müfredat 2021, not ortalaması 2.10 | hedef: Önce AKTS (varsayılan)
Seçilen dersler (0)
Doğrulandı (... ECTS total 0, cap 30 (gpa=2.1))                                        exit=0
```
(run 3: see B3.)

Open questions for the member: none.
Decisions taken: none.
Next: idle until chief-b forwards A1–A6 / B1–B5 or posts a new task in b-answers.md.
