# Independent review — pair10_teamCluster (reviewer session, read-only)

Date 2026-12-02, about 15:10-15:30. Working tree as found (it changed during the review: solver f013366,
UI v3 5aacd60/f806460, REPORT.md 200 -> 203 lines, DECISIONS.md 66 -> 70 lines). The web visuals were NOT
checked in a browser (no browser tool in this session); the web part was tested through the API and the source.
Severity: BLOCKER (gets the file or submission rejected) / MAJOR (a stated requirement only partly met) / MINOR.

## Verdict
No BLOCKER. Limits, headings, zip pre-checks, all test runs pass. 4 MAJOR, about 12 MINOR.

## Top 5 fixes
1. MAJOR Sources (REPORT.md:184-187) leaves out three outside sources the shipped UI uses: (a) the Nunito font,
   loaded at run time from Google Fonts (web/static/index.html:8-10); (b) the UI look and colours taken from the
   timetable page (DECISIONS.md:60 "timetable-page look"; curriculum colours #800000 / #1A237E in style.css);
   (c) the optional ESOGU logo (router.js:68-85 loads assets/esoguLogo.png, git-ignored; DECISIONS.md:69).
   "No code or text from before the assignment" is then too strong. Add one line for each.
2. MAJOR AI use (REPORT.md:3-19): the text says "one lead agent and three worker agents" per member, but
   handoffs exist for b-drill, b-tool, a-mutation, a-report-audit, b-backend, ui-design/logic/review and this
   reviewer; most have no table row (purpose, parts, how verified). The PDF asks for every use.
3. MAJOR Input (REPORT.md:89-99): the PDF names "course packages" (wanted or unwanted) as an input kind; the
   word appears nowhere in REPORT/DECISIONS/CONTRACT (grep -i 'package\|paket' -> no hit). Say in one line
   that a package = an elective group (`electives` count; 0 = not wanted; avoid_courses for single courses).
4. MAJOR DECISIONS.md format: line 38 has 6 fields ("... | accept only data-key codes | simpler | chief-b*");
   lines 41-44 (13:56) come after 13:59 lines (the PDF says "in the order you take them"). Members decide
   whether to fix line 38 in place (append-only rule) or add a correcting line; at least merge the two last fields.
5. MINOR stale numbers in REPORT: self-test "27 cases" (REPORT.md:166) -> now 32 PASS, 0 failed; mutation
   "run on 14 profiles" (REPORT.md:174) -> the run lists 15 runs (13 profiles + 2 objective variants);
   scenarios "up to 3" (DECISIONS.md:58) vs "Up to 5" (REPORT.md:47; server.py:31 default 3, max 5) -
   say "default 3, at most 5" once.

## 1. Submission contract
| Item | Result | Evidence |
|---|---|---|
| Line limits / 120 chars | ok | check_limits.sh: REPORT 203/250, TESTS 78/150, DECISIONS 70/100; python char and byte check: no line >120 |
| REPORT line 1 + 13 headings | ok | `# pair10_teamCluster`; 13 `##` headings exact, in order (python compare = True) |
| TESTS block format | ok | T1-T8 each `## Tn:` + Input / Selection / Notes |
| DECISIONS line format | MAJOR | see fix 4 (line 38: 6 fields; lines 41-44 out of order). All sections named are REPORT sections |
| English in the 3 files | MINOR | DECISIONS.md:40 "Yarıyıl 5/7" is a Turkish word (write "semester 5/7"); group names in TESTS.md:30-31 are page data (ok) |
| Turkish only in supplementary/ | ok | supplementary/tr/ (2 files) |
| No images | ok | find: no png/jpg/svg/pdf; make_zip: no image files, no image tags. Logo is git-ignored, loaded only if present |
| No names / student numbers | ok (partial check) | grep for 10+ digit numbers, emails, home paths: none. make_zip note: private_words.txt missing, so the name-word check did not run - create it locally with both members' names/numbers and re-run |
| Instructor names | MINOR | public page data, not member identity: T5_profile.json ("Değirmenci"), handoffs/a-parser.md:21. Allowed by the PDF; consider a placeholder in the handoff |
| Sources complete | MAJOR | fix 1 |
| Zip dry run | ok | `python supplementary/tools/make_zip.py --dry-run` -> all checks ok, 93 files, exit 0. data/raw, tool/out, .venv excluded |

## 2. PDF requirements: met / partly / missing
| Requirement | Status | Where |
|---|---|---|
| Works from the live page at run time | met (CLI); partly (web) | parser.fetch every CLI run. The web server fetches at start and on /api/reload only, so a long-running server solves on its start-time copy: say so in REPORT or refetch per solve (MINOR) |
| A page in this format, not only spring | met | fall page via --url: T1 8 courses 29 ECTS, T1/T3/T4 all VALID by validator --url; via web link field: 51 courses, T1 VALID |
| Any class year | met | years 1-4, YL tested (T1-T6); `{"year":"Dk"}` gives 0 courses, exit 0, no hint in the CLI (MINOR: print the web's "no compulsory course" warning) |
| Input kinds: hours, courses, instructors, packages, wanted/unwanted | partly | all present in CONTRACT s.2; "packages" not named (fix 3) |
| Output: codes and sections | met | CLI table and --json |
| Objective decided and justified with test students | met | REPORT Objective + TESTS T1-T8 |
| Objective change shown for a test student | met | T7 four runs; re-run matches REPORT table exactly |
| Checks with evidence | met | validator, selftest, run_all, mutation, drill; numbers partly stale (fix 5) |
| How to run on another computer | met | venv + requirements + commands work; MINOR: show `--url <link>` in the command (PDF: "from a timetable link") |
| Data: what, how, difficulties | met | REPORT Data; numbers verified |
| Not closing agent sessions / AI-use log | n/a here | |

## 3. REPORT vs reality (12 claims re-run, from supplementary/ with ../.venv/bin/python)
| Claim (REPORT line) | Result |
|---|---|
| 78 meetings, 76 sections, 56 courses, 55 codes (133) | true: parser.summary -> 56 / 55 / 76 / 78 |
| 14 bands: lunch, evening, 3 hard, 1 soft (130) | true: evening=5, hard=3, lunch=5, soft=1 |
| T7 table, 4 runs (116-119) | true: ects 33/32/30/28, prefs 0/1/1/0, days 4/4/4/3, gaps 5/5/2/5 |
| Calculus II B = Wed 15-17 + Thu 11-13 (TESTS:15) | true (CLI timetable) |
| Exit codes 2 / 3 (150) | true: bad --objective -> 2; example.invalid -> 3; example.com (no cards) -> 3 |
| Validator command (148) | true: validate.py on the CLI's --out file -> valid, exit 0 |
| Self-test 27 cases, 0 failed (166) | stale: 32 PASS, 0 failed |
| Mutation: 8 mutants, 7 caught, M2 survives (171-175) | true (1:54 min); "14 profiles" -> 15 runs |
| run_all: all PASS, about 12 s (177) | true: 11 PASS, 0 DRIFT, 0 INVALID; 5.8 s here |
| Functions table names (69-87) | true: parser.fetch/parse_html/parse, solver.build_model/search/solve, cli.run/validate_profile, page_reader.load, checks.validate exist |
| tool.ders_sec --profile T2 --hedef 2 (155) | true: same 8 sections, "Doğrulandı", exit 0 |
| Fall page works without code changes (159-160) | true (see section 2) |

## 4. Web site (API + source; visuals unverified)
- ok: GET / 200; /api/meta; POST /api/solve with T2 -> same 8 sections as CLI/TESTS, 30 ECTS, verdict valid,
  3 scenarios, each valid. Path traversal (`/../server.py`, `%2e%2e`) -> 403.
- ok: reload good link (fall page, 51 courses) then back to spring (56 courses) - server left on spring.
  file:///etc/passwd -> 400 "Bağlantı http:// veya https:// ile başlayan..."; 404 link -> 503; non-timetable -> 400.
- ok: profile errors are Turkish and specific (year, curriculum, gpa 0-4, day Mon..Fri, end>start, unknown code).
- MAJOR (UI): not-placed reasons, notes and validator violations are shown raw in English
  (app.js:335 `n.reason`; e.g. "load cap 30 ECTS (selection 30 + 2 > 30)"). A Turkish student reads the key
  "why" text in English. The CLI tool even labels it "[neden metni çözücüden, İngilizce]". Translate or map.
- MINOR: errors come one stage at a time (year 7 + curriculum 1999 + gpa 5 + bad interval -> only the interval
  error); the objective error says "(Enter = 1)", a CLI phrase.
- MINOR: a retake not offered on the loaded page is a hard profile error (fall page + T2: 400 "sayfada olmayan
  kod 152112017"); `exclude` gets a warning for the same case (DECISIONS:44). Consider a warning + not_placed.
- Static checks: dark theme present (prefers-color-scheme with :not([data-theme=light]) + [data-theme=dark],
  toggle Sistem/Açık/Koyu); breakpoints 1280/900/640 px; print CSS (A4 landscape, active scenario only).
  No image tags or data: images in source. Nunito has fallback `system-ui, -apple-system, "Segoe UI", sans-serif` and
  display=swap, so it works offline with the system font. API.md:112 still says "Font: Inter" (stale).
- UI text: Turkish, clear, student-friendly (home, panel, Hakkında, İletişim); the about page states that the
  page is read live and that results are advice.

## 5. Runs
| Command | Result |
|---|---|
| `python -m module.cli --profile examples/profile_example.json` | exit 0, 8 courses, 30 ECTS |
| `python -m module.cli --profile examples/profile_objective_demo.json` | exit 0, 9 courses, 33 ECTS |
| `python -m tests_students.run_all` | 11 PASS, 0 DRIFT, 0 INVALID, exit 0 |
| `python mutation/run_mutants.py` | exit 0; M0, M2 survive, M1 M3-M8 KILLED |
| `python validator/selftest.py` | 32 PASS, 0 failed, exit 0 |

## Other MINOR
- Project structure (REPORT.md:51-67) omits supplementary/mutation/ and the git-ignored data/raw/.
- Example profile note: a course without 2024 ECTS is "counted as curriculum 2021 ECTS = 4" (CLI note); the
  DECISIONS lines (29, 42) say "counts its T+U hours". Log the 2021 fallback as a decision or align.
- Side effect of this review: running the documented `python -m tool.ders_sec --profile ... --hedef 2` created
  supplementary/tool/out/20261202_152636_{profil,secim}.json (git-ignored, not in the zip). Delete if unwanted.
