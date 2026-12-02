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

## Part 2 baseline review
Date 2026-12-02, after class (reviewer session, read-only). Scope: module/baseline.py, handoffs/a-solver.md
(part 2 section), tr/devir-raporu-M79.md section 2b, orchestration/resume_a_agents.sh. Runs from supplementary/
with ../.venv/bin/python.

### Verdict
No BLOCKER. baseline.py does what the part 2 text and M79's second baseline ask, and the a-solver claims are true
as written. 2 MAJOR (both about how the output goes into TESTS.md / REPORT.md, not about the code), 6 MINOR.

### Findings
1. MAJOR TESTS.md line budget: `--all tests_students` prints 83 content lines (headings and blank lines not
   counted). TESTS.md has 78 lines now, so pasting everything gives about 160 > 150, and the file would not be
   evaluated. Paste only `Baseline:` + `Scores:` (the `Selection:` line is already in each block) and at most a
   one-line summary of the required baseline. Do not paste the `## Tn_profile.json (objective ...)` headings.
   Then run check_limits.sh.
2. MAJOR wording when the baseline is invalid: compare() ranks only on the objective key and ignores validity.
   T3: "Scores: ours vs required baseline (...); baseline better on placed", but that baseline is INVALID
   (152116028-A in unavailable Friday hours). data/raw/bl_neg.json: "equal on every key" for a baseline that
   breaks busy hours. The next line says "valid: no", but a reader of only the Scores line (or REPORT Checks)
   gets it wrong. Suggest the verdict text "baseline better on placed, but INVALID" (or rank invalid last), and
   say it in REPORT Checks.
3. MINOR T7 runs: --all uses one objective, so it covers T7a (T7_profile) and T7c (T7_nogpa) only. T7b and T7d
   need `--profile tests_students/T7_profile.json --objective prefs,ects,compact` and
   `--profile tests_students/T7_nogpa_profile.json --objective compact,ects,prefs` (all 3 objectives run fine,
   see (2) of the checks).
4. MINOR evidence outside the zip: data/raw/bl_neg.json and data/raw/sv_check.py are cited as evidence, but
   data/raw/ is git-ignored and excluded from the zip. Either move them (e.g. tests_students/ or mutation/) or
   cite them as local only.
5. MINOR score() indexes options by (code, section): code `*` names two courses (both section A), so a `*`
   course in a selection could be scored as the other one. No test student has one; note it or key by id.
6. MINOR tr/devir-raporu-M79.md lines 27, 28, 39 are 125 / 121 / 122 characters. The limit is only for the three
   graded files, but the brief asked for 120 here.
7. MINOR devir-raporu 2b plans a REPORT.md section "## After the class". make_zip.py (SECTIONS, line 31/104)
   accepts exactly the 13 part-1 headings, and the part-1 PDF fixes 13 sections. Add a 14th heading only if
   the part 2 text asks for it, and then update make_zip.py SECTIONS too.
8. MINOR baseline_required does not put retakes first (pure code order). Today the retake codes sort first,
   and T7 shows the effect that is documented (152112017-A blocks 2 courses). A dropped retake would make
   that baseline invalid (retake_placed); this is acceptable for a baseline, but say it in one line.

### Checks against the brief
(1) baseline() ignores every wish: `profile` is never read (baseline.py:52-92). Courses = our selection's codes,
    sorted by (code, id); sections in page order. The parser keeps page order (152112005 is the one course
    whose sections are not alphabetic). The first clash-free leaf of a depth-first search is returned; P1+P2
    meetings are tested together. No load cap, which is right because the course set is ours. OK.
(2) score() == solver: ours_matches_solver True for 27/27 (9 profiles x 3 objectives ects/prefs/compact
    orders, --json). The key positions match solver._key (placed, wanted, then the order, then low); compare()
    returns the first position that differs, with higher = better (days/gaps negated as in _key). OK. The
    solver's late tie-break is not in the key, so "equal on every key" is correct.
(3) baseline_required: build_model on {year, curriculum, gpa, retakes, exclude, electives}, so it uses the
    solver's term logic. Fall page T1: 8 courses, equal to ours, valid. Optional slots are skipped; one course
    per compulsory group (`filled`); the elective quota is checked per group; load cap checked per section
    (o.load); otherwise dropped with reasons. Greedy = first section in page order that fits, as documented.
    T4: quota met (short [], unfilled []). OK.
(4) Runs: `-m module.baseline --all tests_students` exit 0, 9 blocks, 0 lines > 120 chars, 1.8 s. Numbers
    plausible and equal to TESTS.md (T1 29, T2 30, T3 26, T4 23, T5 28, T6 9, T7 33, T7_nogpa 30, T8 29).
    The a-solver claims (ours wins on gaps for T3 1.0 vs 2.0 and T5 5.0 vs 9.0, others equal, all baselines
    valid; required-baseline results per student) all match the output. run_all: 11 PASS, 0 DRIFT, 0 INVALID.
    selftest: 32 PASS, 0 failed. data/raw/sv_check.py: 13/13 pruned==full:True, overlaps 0.
(5) No names, emails or user paths in the 4 files (grep). baseline.py is ASCII only, English, all lines <= 120;
    a-solver.md and resume_a_agents.sh lines <= 120. resume_a_agents.sh: `bash -n` ok; idempotent (exits if
    the tmux session exists); uses only `git rev-parse` (read-only); fallback path ~/projects/i2ai has no
    user name in it.
(6) TESTS lines are usable: "Selection:" / "Baseline:" / "Scores:" with an 11-space continuation indent, the
    same as TESTS.md. Use them under findings 1-3.
Re-check after fixes (a-solver): OK. --all and --all --compact exit 0, 0 lines > 120; compact = 35 lines. T3 and
T5 now say "but baseline INVALID (...)"; Selection/Baseline lines unchanged vs the first run; run_all 11 PASS.
Changed since the first review: only module/baseline.py, handoffs/a-solver.md, tr/devir-raporu-M79.md (+ this).
MINOR: --compact prints no student label and sorts T7_nogpa before T7 (block 7 = T7_nogpa, block 8 = T7):
map with care. tr/devir-raporu-M79.md now has 9 lines > 120 chars (27, 28, 39, 40, 45-48, 56; not graded).
