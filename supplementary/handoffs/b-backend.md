# b-backend handoff — 15:04
Status: done

## Done (paths; ownership given to chief-b by M40 for this task)
- module/solver.py
  - Want floor: with floor=True the key now starts with (placed requirements, placed wanted courses).
    Only wanted electives and optional courses (off-term, graduate, extra) count as "wanted" in the floor;
    a wanted retake or own-year compulsory course stays a soft preference (prefs), per chief-b's refinement
    of M40's rule ("istenen seçmelileri kesin yerleştirsin"). Clashing wanted courses: the floor keeps as many
    as fit, the others go to not_placed with the clash reason (_why_not, unchanged).
  - Bound extended with the wanted count (admissible per component, so the search stays exact).
  - search(): new keep / accept / min_floor parameters (keep=1 = the old code path, same tie-break).
  - alternatives(): scenario 2.. = same course set in other sections first (best key first), then other
    course sets; every one keeps all hard rules, the load cap and the best's floor (same required and
    wanted counts).
  - solve(..., scenarios=1): default output unchanged; N > 1 adds result["scenarios"] = up to N items
    {selection, not_placed, score}, item 1 = the main result. Post-processing moved to _describe().
  - The line `if s.kind != "retake": rec(i + 1)` is kept verbatim so mutant M4 still applies.
- tool/core.py: no_compulsory_hint() returns False when the profile has want_courses or electives;
  solve(tt, profile, preset, scenarios=1); check_meetings(url) (validator's own page reading, once);
  verify(..., meetings=None).
- web/server.py: POST /api/solve accepts "scenarios" (int 1..5, default 3, else 400); response adds
  "scenarios": [{rank, label "Senaryo n", selection (HH:MM + room), not_placed, score, verdict}];
  every scenario judged by the validator (page read once per solve). All v1.1 top-level fields unchanged
  and equal to scenario 1.
- web/API.md: v1.2, exact scenario example (from T2), scenarios + wanted-course rules, change note.
- Not touched: module/cli.py, web/static/, validator/, tests_students/expected.json, mutation/.

## Claim
1. Bug case (4th year, want 152118003, 152118033, 152118635, 152118658): all 4 placed for objectives
   1, 2, 3 and curricula 2021, 2024, validator VALID, no "zorunlu dersiniz yok" warning.
2. T2 with scenarios=3: 3 distinct VALID scenarios, scenario 1 = today's selection (= expected.json T2).
3. run_all: 11 PASS, 0 DRIFT (T7 demo unchanged thanks to the elective-only want floor).
4. validator selftest: 0 failed. Mutation: M0 survives, M1 and M3-M8 KILLED (7), M2 survives.
5. Scenario search is exact: with prune=False the scenario lists are identical for T1-T8 and the bug case
   (scenarios=5, objectives ects-first and compact-first); every solve <= 0.02 s.

## Evidence (from supplementary/; scratch scripts in the session scratchpad, not in the repo)
Server on port 8011 (python -m web.server --port 8011, stopped after), POST /api/solve:
```
200 2021 1 ['152118003-A', '152118033-A', '152118635-A', '152118658-A'] valid=True warnings=[] scen=1 all_valid=True
200 2021 2 [same 4] valid=True warnings=[] scen=1 all_valid=True
200 2021 3 [same 4] valid=True warnings=[] scen=1 all_valid=True
200 2024 1 [same 4] valid=True warnings=[] scen=1 all_valid=True
200 2024 2 [same 4] valid=True warnings=[] scen=1 all_valid=True
200 2024 3 [same 4] valid=True warnings=[] scen=1 all_valid=True
== T2 scenarios=3
200 top-level == expected.json T2: True ects 30
1 Senaryo 1 [152112017-B 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114021-A 152114024-B] valid=True
2 Senaryo 2 [... 152114015-B ...] ects=30 days=4 gaps=2.0 valid=True
3 Senaryo 3 [152112017-B 152114004-B 152114012-A 152114014-A 152114015-A 152114020-A 152114021-A 152114024-B] valid=True
distinct: 3 scenario1 == top-level: True
scenarios 0 / 6 / "3" / true -> 400 ["scenarios: 1 ile 5 arasında bir tam sayı olmalı"]; scenarios=1 -> 1 item; default -> 3
4th year, empty profile -> warnings ['Bu dönem zorunlu dersiniz yok; seçmeli seçin.'] (hint kept there)
```
Solver directly (core.solve + validator.validate_selection with the validator's own page reading):
```
2021 1/2/3 and 2024 1/2/3: ['152118003-A', '152118033-A', '152118635-A', '152118658-A'] all4 valid=True hint=False
```
Bug case has 1 scenario only: each wanted course has one section and no other slot exists for this profile.
Clash check (want 152118658 + 152117111, which clash, + 152118635): 2 of 3 placed, not_placed
"152117111-A: clashes with 152118635-A (Wed 12:00-15:00), 152118658-A (Wed 09:00-12:00)".
```
..\.venv\Scripts\python -W ignore -X utf8 -m tests_students.run_all
PASS T1 29 | T2 30 | T3 26 | T4 23 | T5 28 | T6 9 | T7a 33 | T7b 32 | T7c 30 | T7d 28 | T8 29 (all valid=True)
11 PASS, 0 DRIFT, 0 INVALID of 11   exit=0
..\.venv\Scripts\python -X utf8 validator/selftest.py   -> 0 failed
PYTHONUTF8=1 PYTHONIOENCODING=utf-8 ..\.venv\Scripts\python -W ignore -X utf8 mutation/run_mutants.py
M0 survived | M1 KILLED | M2 survived | M3 KILLED | M4 KILLED | M5 KILLED | M6 KILLED | M7 KILLED | M8 KILLED
```
Before the refinement (want floor for every wanted course) T7a and T7d drifted (T7a 33 -> 32 ECTS,
152114023-B -> 152114012-A; T7d 28 -> 27 ECTS, same swap); the elective-only rule removed both drifts.

## Open questions for the member (via chief-b)
1. (answered 15:00) Floor order: required first, then wanted — kept.
2. (answered 15:00) Strict-subset scenarios are now hidden (see Update 15:04).
3. mutation/run_mutants.py (member A's) crashes on Windows without PYTHONUTF8=1 (child output decoded as
   UTF-8 from cp1254, then f.write(None)). Report to member A; works with the env vars above.

## Decisions taken
- 14:2x | M40 (via chief-b): wanted courses join the floor; refined: only wanted electives / non-compulsory
  wanted courses, own-year compulsory stays soft; no "no compulsory" hint with want_courses or electives;
  scenarios up to 3 by default (max 5), each verified by the validator; API v1.2 only adds fields.

- 15:00 | M40 via chief-b: floor order required first, then wanted (kept); hide scenarios that are a strict
  subset of an earlier scenario, return fewer if needed.
- 15:00 | M40 via chief-b: POST /api/reload takes an optional url (http/https only); the new page is used by
  meta, solve and the validator; on failure the previous timetable stays. Semester rule and curriculum list
  unchanged (accepted limits).

## Update 15:04 — subset rule + reload url
Done:
- module/solver.py alternatives(): an alternative whose (code, section) set is a strict subset of an earlier
  scenario is skipped; the search widens (keep x4, up to MAX_KEEP = 256 ranked leaves) to find non-subset
  ones, else fewer scenarios come back. T6 (YL, extra courses) now gives 1 scenario (ects-first), was 3.
- web/server.py: State.reload(url=None) fetches the given url (default current); only on success are the
  timetable AND url replaced; State.current() returns (timetable, url) under one lock so a solve and its
  validator check always use the same page. reload_url() accepts only str http/https links with a host.
  Errors: 400 bad url / not a timetable page (Turkish), 503 unreachable or HTTP error status. The response
  adds source_url and courses. GET /api/meta keeps source_url (now of the current page).
- web/API.md v1.2: reload section rewritten, subset rule, change note.
Evidence:
```
scenarios=5, pruned vs exhaustive, T1-T8 + bug case, ects-first and compact-first:
  every line "prune==exhaustive subsets=False", <= 0.02 s; T6 n=1 (ects) / n=2 (compact), others n=5,
  bug case n=1
Server on 8011 + a local copy of the page served on 8012 (both stopped after):
400 {"url": "ftp://example.org/x.html"} -> Bağlantı http:// veya https:// ile başlayan bir web adresi olmalı.
400 {"url": "javascript:alert(1)"} -> (same)       400 {"url": "ders_programi.html"} -> (same)
400 {"url": 5} -> Bağlantı (url) metin olmalı.
503 {"url": "http://127.0.0.1:9/none.html"} -> Ders programı sayfasına ulaşılamadı. ConnectionError: ...
400 {"url": "http://127.0.0.1:8011/"} -> Bu bağlantıdaki sayfa ders programı olarak okunamadı.
    ValueError: no course cards found on the page
503 {"url": "http://127.0.0.1:8012/does_not_exist.html"} -> Ders programı sayfasına ulaşılamadı. HTTPError: 404
  after every failure: meta source_url still the live page; solve 200 valid=True scen=3
reload local copy: 200 {'fetched_at': ..., 'source_url': 'http://127.0.0.1:8012/page.html', 'courses': 56}
  meta source_url = http://127.0.0.1:8012/page.html; solve 200 valid=True, scenarios [True, True, True]
  local server log: GET /page.html at reload, one more GET /page.html during the solve (= the validator
  read that same url, once for all scenarios), one more at the empty-body reload
reload {} -> 200, keeps http://127.0.0.1:8012/page.html
reload back to the live url -> 200, source_url live page; solve valid=True [True, True, True]
..\.venv\Scripts\python -W ignore -X utf8 -m tests_students.run_all -> 11 PASS, 0 DRIFT, 0 INVALID, exit 0
..\.venv\Scripts\python -X utf8 validator/selftest.py -> 0 failed
mutation (PYTHONUTF8=1): M0 survived, M1 M3 M4 M5 M6 M7 M8 KILLED, M2 survived
```

## Next
Nothing pending; DECISIONS.md lines are for chief-b to write. The UI (member A) can now send
{"url": ...} to POST /api/reload and "scenarios" to POST /api/solve.
