# b-tool handoff — 2026-12-02 14:11
Status: done (brief's "done when" met: one interactive and one --profile run, both validator-verified)

Done (all in supplementary/tool/, owned by M40; nothing outside it edited):
- `core.py` — all logic, no input()/print() (web-reusable, decision 13:38): answer parsers that return
  (value, Turkish error), profile building (contract v1.2), `solve` via module.solver.solve, `verify` via
  validator.validate_selection (re-reads the live page itself), Turkish report with weekly grid, `save`.
- `ders_sec.py` — `python -m tool.ders_sec` (questions) or `--profile FILE` (no questions);
  `--hedef 1|2|3` (1 ECTS first = ects>prefs>compact, 2 preferences first = prefs>ects>compact,
  3 compact week first = compact>ects>prefs), `--url`, `--out-dir`.
  Exit codes: 0 verified, 1 validator violations, 2 bad input, 3 page unreachable, 4 no valid selection.
- `ders_sec.bat` (Windows, repo .venv, UTF-8 code page) and `ders_sec.sh` (macOS/Linux, ../.venv/bin/python
  or python3). `.gitignore` keeps `out/` (saved profiles/selections) out of git (checked with check-ignore).
- Answer checks (ask again with a reason): year; 2021 yes/no (default no = 2024); gpa 0–4, comma accepted;
  codes must be on the page for retakes and wanted courses ('?' lists the page's courses by column);
  bare `*` is refused with the two ids `*@1`, `*@3`; passed codes not on the page are accepted with a note;
  passed ∩ retake refused; busy times "Cum 13-18, Pzt 9-12" (Turkish day names or short forms, 9 / 13:30,
  a bare day = whole day 08:00–23:59, start < end); instructors must match a page instructor (substring,
  case/accent-insensitive); electives as "group no = count" from the numbered list of page groups.
- Wanted graduate or `*` courses are also put in `extra_courses` (decision Q5, 14:00).

Claim: the tool turns Turkish answers into a contract-v1.2 profile, gets the solver's selection on the live
page and prints the independent validator's verdict; both runs below were "Doğrulandı" (exit 0).

Evidence 1 — --profile run (from supplementary/):
```
$ ../.venv/Scripts/python -W ignore -m tool.ders_sec --profile examples/profile_example.json
Öğrenci : 2. sınıf, müfredat 2024, not ortalaması 2.75 | hedef: Önce AKTS (varsayılan)
Seçilen dersler (8)
  152112017   B        5  CALCULUS II [alttan]
  152114004 A 5 | 152114012 A 5 | 152114014 B 2 | 152114015 A 5 | 152114020 B 2 | 152114021 A 4 |
  152114024 B 2                                   (8 rows, shortened here)
  AKTS toplamı 30, yük 30 / üst sınır 30
Yerleştirilemeyenler (3): 151014212 (load cap), 152114023 (clashes), Teknik Olmayan Seçmeli 0 of 1
Doğrulandı (bağımsız doğrulayıcı sayfayı yeniden okudu; ECTS total 30, cap 30 (gpa=2.75))
Kaydedildi: tool/out/20261202_141029_profil.json, tool/out/20261202_141029_secim.json
exit=0
```
Evidence 2 — interactive run; answers typed (piped, one per line, wrong ones on purpose):
`5`, `1`, Enter, `3,4`, `12345678`, Enter, `152112006 999999999`, `Cuma 9-12, Pzt 18-9`, `Cum 9-12`,
`zzzz`, Enter, `*`, `*@1`, `9=1`, Enter, `3`
```
Sınıfınız (1-4, YL, Dk): 5
  ! Sınıf 1, 2, 3, 4, YL veya Dk olmalı.
Alttan alacağınız (kaldığınız) dersler, kodlar (Enter = yok): 12345678
  ! Bu dönem sayfada olmayan kod: 12345678 ('?' yazarsanız listeyi görürsünüz)
Geçtiğiniz / almak istemediğiniz dersler, kodlar (Enter = yok): 152112006 999999999
  (bu dönem sayfada yok, önemsiz: 999999999)
Dolu olduğunuz saatler ...: Cuma 9-12, Pzt 18-9
  ! 'Pzt 18-9': başlangıç bitişten önce olmalı.
Almak istemediğiniz hocalar ...: zzzz
  ! Sayfada bu isimle hoca yok: zzzz (isimden bir parça da yazabilirsiniz)
Özellikle istediğiniz dersler ...: *
  ! '*' kodu iki farklı derse ait; hangisi olduğunu yazın: *@1, *@3
Hangi gruptan kaç ders? ...: 9=1
  ! Grup numarası 9 yok; 1 ile 6 arası olmalı.
Öğrenci : 1. sınıf, müfredat 2024, not ortalaması 3.40 | hedef: Önce sıkışık hafta (az gün, az boşluk)
Seçilen dersler (7): 151012209 F, 151012214 E, 152112005 B, 152112011 A, 152112014 A, 152112017 B,
  152112020 B — AKTS toplamı 22, yük 22 / üst sınır 45; weekly grid printed (Mon–Thu, 09:00–18:00)
Yerleştirilemeyenler (2): 152112019 "152112019-A clashes with 152112005-B (Thu 14:00-17:00)",
  * "*-A fits but lowers the objective"       [my note: 152112019-B is Fri 9–12, the busy time given]
Doğrulandı (bağımsız doğrulayıcı sayfayı yeniden okudu; ECTS total 22, cap 45 (gpa=3.4))
exit=0
```
Evidence 3 — Windows launcher: `cmd /c "tool\ders_sec.bat --profile examples\profile_objective_demo.json
--hedef 2"` -> "Önce tercihlerim", 9 courses, "Doğrulandı (... ECTS total 32, cap 45 (gpa=3.2))", exit 0.
Not run: ders_sec.sh (no macOS/Linux here; M79 can try it).

Found for M79 (parser owner, evidence; not edited by me):
- Parser drops the tooltip T+U row of the two `*` courses: page has `* (A)` T+U `2 + 0` and `* (*)` `3 + 0`,
  parser output has `curricula: {}` for `*@1` and `*@3`, so the solver notes "*: no ECTS and no T+U on the
  page, counted as 2 weekly class hours". The numbers agree today only because the class hours equal T+U.
  Check: `grep -o 'tooltip-title">\* ([^)]*)</div><table class="tooltip-table">.\{0,80\}' page.html`.
- `not_placed` uses code `*`, not the id `*@1`, so the student cannot tell which `*` course is meant.
- Parser prints a `datetime.utcnow()` DeprecationWarning (module/parser.py:301) on every run; the tool
  hides nothing, so students see it on stderr unless Python runs with `-W ignore`.

Known limits: solver reasons in "Yerleştirilemeyenler" stay English (labelled as such); old course codes
(e.g. 152112016 for 152112020) are not accepted (decision b-audit Q3, 14:00).

Open questions for the member: none (brief's assumptions used).
Decisions taken: none new.
Next: none; ready for chief-b to review and commit supplementary/tool/.

## Round 3c (chief-b subagent) — 2026-12-02 14:25
Status: done. Fixes drill issues B3 and B4 (supplementary/handoffs/b-drill.md). Files: tool/core.py, tool/ders_sec.py.
Changes:
- B4: `core.parse_codes`, `core.parse_busy`, `core.parse_electives` collect every problem in one answer (bad
  format, ambiguous `*`, unknown code / each bad busy part / each bad group part) and return them in one
  message, one problem per line (`core.join_errors`). `ders_sec.ask` prints each line with "  ! ".
- B3: `core.no_compulsory_hint(result, profile)` is True when the result is feasible, the student chose no
  electives, no compulsory/elective course was placed and nothing other than the student's own retakes or
  wanted courses is in not_placed. Warning text `core.NO_COMPULSORY_WARNING` = "Bu dönem zorunlu dersiniz
  yok; seçmeli seçin."; `core.group_lines(tt)` lists the page's elective groups (same numbering as the
  question). Interactive: warning + groups, then "Seçmeli sorusuna dönmek ister misiniz? (E/h)" (Enter = yes)
  -> electives question again -> re-solve. --profile: warning + groups only. New `core.parse_yes`.
- core.py still has no input()/print() (grep: only the docstring mentions them); no line over 120 chars.
Evidence (from supplementary/, `P = ..\.venv\Scripts\python -W ignore -X utf8 -m tool.ders_sec --out-dir <scratch>`,
answers piped on stdin as in the drill handoff):
```
Run 1 (`""`, `"   "`, `2`, Enter x9): 2x "! Sınıf 1, 2, 3, 4, YL veya Dk olmalı." ... Seçilen dersler (8),
  AKTS toplamı 29, yük 29 / üst sınır 30, Doğrulandı (... ECTS total 29, cap 30 ...)        exit=0
Run 2 (`3`, Enter, Enter, `15211201 152112017x`, `152112017`, Enter x3, `abc`, Enter, `1=x`, Enter, `4`, Enter):
Alttan alacağınız (kaldığınız) dersler, kodlar (Enter = yok): 15211201 152112017x
  ! Ders kodu rakamlardan oluşur (örn. 152112017): 152112017x
  ! Bu dönem sayfada olmayan kod: 15211201 ('?' yazarsanız listeyi görürsünüz)
Alttan alacağınız (kaldığınız) dersler, kodlar (Enter = yok): 152112017
  ... Seçilen dersler (7) ... 152112017 B 5 CALCULUS II [alttan] ... Doğrulandı (ECTS total 28, cap 30)  exit=0
  (both bad tokens now reported in one attempt; before, 15211201 only showed after the next try)
Run 3 (`4`, `e`, `2,10`, Enter, Enter, `Cum 18-13`, `Cmt 9-12`, `Cum 25-26`, `Cum 13-18, Çarşamba`, Enter x4,
  then new: Enter (= yes, go back), `1=1`):
Uyarı: Bu dönem zorunlu dersiniz yok; seçmeli seçin.
Seçmeli gruplar:
  1) Teknik Olmayan Seçmeli   152116029, 152117130, 152118658
  2) Teknik Seçmeli 1         152117135
  ... (6 groups)
Seçmeli sorusuna dönmek ister misiniz? (E/h):
Hangi gruptan kaç ders? (örn. 1=1, 4=2; Enter = hiç): 1=1
Seçilen dersler (1)  152116029 A 4 FOTOĞRAFÇILIK VE MEDYA [seçmeli]
Doğrulandı (bağımsız doğrulayıcı sayfayı yeniden okudu; ECTS total 4, cap 30 (gpa=2.1))       exit=0
Run 3b (busy answer `Cum 18-13, Cmt 9-12, Cum 25-26`, then `h` to the new question):
  ! 'Cum 18-13': başlangıç bitişten önce olmalı.
  ! 'Cmt 9-12' anlaşılmadı. Örnek: Cum 13-18, Pzt 9-12 (gün tek başına = bütün gün)
  ! 'Cum 25-26': saat 9, 13 veya 13:30 gibi yazılmalı.
  Uyarı: ... ; dönmek ister misiniz? h -> Seçilen dersler (0), Doğrulandı (ECTS total 0, cap 30)  exit=0
--profile <scratch>/y4_noelec.json (year 4, curriculum 2021, gpa 2.1, Fri 13-18 busy, no electives):
  Uyarı: Bu dönem zorunlu dersiniz yok; seçmeli seçin. + the 6 groups; no question; Seçilen dersler (0),
  Doğrulandı (ECTS total 0, cap 30 (gpa=2.1))                                                   exit=0
$P --profile tests_students/T2_profile.json:
  Öğrenci : 2. sınıf, müfredat 2024, not ortalaması - | hedef: Önce AKTS (varsayılan)
  Seçilen dersler (8)  AKTS toplamı 30, yük 30 / üst sınır 30
  Doğrulandı (... ECTS total 30, cap 30 (gpa=None); no gpa in the profile: cap 30)            exit=0 (no warning)
```
Note: piped runs need one more answer than before when the warning fires (run 3); without it the tool stops at
EOF with exit 2 ("Girdi bitti").
Open questions for the member: none. Decisions taken: none (warning text and behaviour given by chief-b).
