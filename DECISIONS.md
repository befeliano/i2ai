2026-12-02 13:20 | Problem design | site or tool? | local command-line module, no web deploy | spec: run on own PC
2026-12-02 13:20 | Data | no JSON, page may change | fetch and parse live HTML every run, no cache | spec requires it
2026-12-02 13:20 | How to run it | language | Python 3 (requests + BeautifulSoup) | known to team, good HTML parsing
2026-12-02 13:25 | Problem design | graduate (YL/PhD) sections | keep in data, rank low, never drop | rarely taken
2026-12-02 13:25 | Objective | one failed lower-year course | always placed (hard constraint) | avoid falling behind
2026-12-02 13:25 | AI use | member B agent setup | orchestrator Opus 5.5 high + 3 Opus 5.5 medium | bounded tasks
2026-12-02 13:26 | Other topics | who does what | A = M79: code, agent rules; B = M40: docs, tests, validator | split
2026-12-02 13:34 | AI use | brief hides a note to AI agents | accepted: agents give options, members decide | learning
2026-12-02 13:34 | AI use | agents on 2 PCs | 2 chiefs Opus high, 3 workers each Opus medium; repo as channel | audit
2026-12-02 13:38 | Problem design | interface | CLI now; core is a plain Python API, web-wrappable later | M40 and M79
2026-12-02 13:38 | How to run it | language | Python 3, confirmed by M40 (was an agent proposal) | team knows it
2026-12-02 13:39 | Objective | objective | ECTS > prefs met > fewest days/gaps | a course beats a nicer week
2026-12-02 13:39 | Objective | objective order | the order is a CLI option | shows 'when the objective changes'
2026-12-02 13:39 | Objective | hard rules | no overlap, P1+P2, retake, unavailable hours, unwanted course/teacher | M79
2026-12-02 13:39 | Objective | page overlays (lunch, prayer, dean) | ignored for students | cards already respect them
2026-12-02 13:39 | Input | input format | one JSON profile file, fields in contracts/CONTRACT.md | no extra library
2026-12-02 13:39 | Objective | elective count | student gives a count per group, default 0 | the page does not say; M79
2026-12-02 13:39 | Objective | retake does not fit (Q8) | drop own-year course with least ECTS, list in not_placed | M79
2026-12-02 13:39 | Data | parsing approach | BeautifulSoup over card data-* + tooltip for ECTS | stable structure; M79
2026-12-02 13:44 | Objective | overlays: old reason false (b-audit) | still ignored: makers' rules, not student's | M79
2026-12-02 13:47 | Objective | literal order may pick almost nothing | required courses first (floor), then order | M79
2026-12-02 13:47 | Objective | own-year compulsory set | template semester == 2*year, not page column | curriculum rules
2026-12-02 13:47 | Objective | course without ECTS (`*`) | counts 0, shown in notes | no invented numbers; M79
2026-12-02 13:47 | When the objective changes | demo student | 2nd-yr retaking Calculus II, objective_demo.json | M79
2026-12-02 13:51 | Checks | validator checks (1) | section exists, no overlap (minutes), P1+P2, 1 per course | M40
2026-12-02 13:51 | Checks | validator checks (2) | retake placed, free hours kept, no unwanted course/teacher/twin | M40
2026-12-02 13:51 | Other topics | test students | C1-C6 of b-tests + objective demo of A | M40: covers open questions
2026-12-02 13:54 | Checks | load cap (set at 13:30) | max 30 ECTS; 45 if gpa >= 3.00; no gpa -> 30 | M40
2026-12-02 13:54 | Checks | course without ECTS, in the cap | counts its T+U hours (solver: 0) | M40; sent to M79
2026-12-02 13:54 | Checks | validator vs solver (cap, twins) | validator keeps both invalid; M79 asked to add | M40
2026-12-02 13:55 | Checks | unwanted instructor vs rotation/TBD (Q9) | rotation partners count, TBD never matches | M40
2026-12-02 13:55 | Objective | tie-break among equal selections (Q12) | fewest meetings after 17:00 | M40, sent to M79
2026-12-02 13:55 | Checks | extra validator check | codes in profile 'exclude' must be absent | M40: passed courses
2026-12-02 13:59 | Other topics | M40 delegates open choices | lines marked * are chief-b's picks | can be overruled
2026-12-02 13:59 | Objective | page bands: M40 hard vs M79 ignored | ignored; student lists own unavailable | chief-b*
2026-12-02 13:59 | Objective | why bands ignored | as hard, 1st years get 0 valid sets, no Turkish II | b-audit data
2026-12-02 13:59 | Objective | load cap vs full own-year set | cap stays hard; solver drops by objective | chief-b*
2026-12-02 13:59 | Input | old/new course codes on cards | accept only data-key codes | simpler | chief-b*
2026-12-02 13:59 | Objective | graduate and `*` courses for undergrads | only if named in extra_courses | chief-b*
2026-12-02 13:59 | Objective | off-term courses (Yarıyıl 5/7) | allowed as electives of their group | chief-b*
2026-12-02 13:56 | Objective | load cap in solver | hard; may cut own-year compulsory, objective picks | M79 agrees
2026-12-02 13:56 | Objective | course without ECTS | counts its T+U hours (replaces 'counts 0') | as validator; M79
2026-12-02 13:56 | Objective | equivalent courses | a retake/wanted course covers its curriculum group | M79
2026-12-02 13:56 | Input | exclude code not on page | warning, run continues | passed course may not be offered; M79
2026-12-02 14:03 | Problem design | 2021/2024 mix | default 2024; 2021 only if the student says so | keep it simple; M40
2026-12-02 14:03 | Problem design | way of working | go on stated assumptions, log them, revisit if a test fails | M40
2026-12-02 14:03 | How to run it | a tool for students | interactive front end over the module API, no JSON | M40
2026-12-02 14:05 | When the objective changes | T7: ects- and prefs-first agree | show compact-first too | data
2026-12-02 14:06 | Objective | graduate/`*` courses for undergrads | offered if in extra_courses or want_courses | M79
2026-12-02 14:06 | When the objective changes | T7 demo | gpa 3.2 (ects vs prefs) + no gpa (compact-first) | both
2026-12-02 14:19 | Checks | mutant M7 (twins) killed only by extra profiles | add test student T8 with a twin | chief-b*
2026-12-02 14:19 | Checks | mutant M2 survives (valid but worse) | expected selections in run_all.py catch it | chief-b*
2026-12-02 14:27 | How to run it | web interface now | local stdlib server + static page over tool.core | M40
2026-12-02 14:27 | AI use | web UI builders | Sonnet 5.5 high (UI), Opus 5.5 medium (server); cross-review | M40
2026-12-02 14:27 | Other topics | UI style | Inter font, calm navy/white palette, rounded buttons, no image files | M40
2026-12-02 14:30 | Other topics | who builds the web interface | handed to M79 entirely (server, UI, API) | M40 asked
2026-12-02 14:46 | Objective | compact-first dropped a 4th year's wanted courses | wanted courses always placed | M40
2026-12-02 14:46 | Questions your design answers | equal or near plans | return up to 3 scenarios, best first | M40
2026-12-02 14:46 | Other topics | ownership | backend (solver, server, API) to chief-b; UI (web/static) to M79 | M40
2026-12-02 14:49 | Other topics | web UI style | timetable-page look (M79's restyle) kept, made premium | M40 agreed
2026-12-02 14:50 | Objective | want floor too wide (T7 demo) | only wanted electives/extras join the floor | M40
2026-12-02 14:56 | Other topics | web UI look | no emojis, wider full-width layout | M40
2026-12-02 14:59 | How to run it | new term page | link field in web UI + reload API; pipeline fetches live | M40
2026-12-02 14:59 | Other topics | known limits | spring-only own-year rule; curricula 2024/2021 fixed | M40 accepts
2026-12-02 14:59 | Objective | floor order | required courses first, then wanted electives | chief-b*
2026-12-02 14:59 | Questions your design answers | scenario that is a subset of an earlier one | hidden | chief-b*
2026-12-02 15:09 | Objective | fall page gave 0 courses | term from data: odd semesters = fall, year y = 2y-1 | M40
2026-12-02 15:16 | Other topics | UI v3 | cream/navy, rounded font, centred-logo navbar, sidebar, home, toasts | M40
2026-12-02 15:16 | Other topics | university logo in UI | local git-ignored file; text wordmark in the zip | no images
2026-12-02 15:16 | AI use | UI v3 agents | Sonnet 5.5 design + Sonnet 5.5 logic, Opus 5.5 review | M40
2026-12-02 15:25 | Questions your design answers | pick a scenario | 'Bu senaryoyu seç'; download, print use it | M40
2026-12-02 15:28 | Other topics | logo not on M79 PC | logo in the repo, excluded from the zip | no images in zip
2026-12-02 16:09 | How to run it | easy start for the instructor | baslat.bat / baslat.sh launcher (packaging) | M40
2026-12-02 18:57 | After the class | after-class work split | sequential, not parallel: M79 first, then M40 | M79
2026-12-02 19:07 | Checks | assignment baseline | our courses, code order, page section order, 1st clash-free | M79
2026-12-02 19:07 | Checks | assignment baseline: wishes | ignored (hours, instructors, wanted courses, objective) | M79
2026-12-02 19:07 | Checks | required baseline (both kept) | retake + own-year compulsory + elective quota, no wish | M79
2026-12-02 19:07 | Checks | required baseline: load | ECTS cap kept; a course that does not fit is dropped, listed | M79
2026-12-02 19:07 | Checks | judging both baselines | scored by our objective; validator run; invalid = INVALID | M79
2026-12-02 19:45 | After the class | extra time taken | M79 about 2 hours, M40 about 2 hours | members' statement
2026-12-02 19:45 | After the class | why extra time (1) | baseline task given only in part 2 | step 1 froze code
2026-12-02 19:45 | After the class | why extra time (2) | update TESTS, REPORT, DECISIONS; final reports | part 2 text
2026-12-02 19:45 | AI use | M40 after-class setup | lead + workers b-tests, b-validator, b-audit; Opus 5.5 medium | M40
2026-12-02 19:45 | AI use | M40 after-class checks | each worker's output cross-reviewed by another worker | M40
