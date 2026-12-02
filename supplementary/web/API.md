# Web API contract v1.2 (owner: M79 / chief-a; v1.2 by chief-b) — the only link between web-ui and web-server

Server: `python -m web.server` from `supplementary/` (stdlib only: http.server + json), default
http://127.0.0.1:8000. It serves `web/static/` at `/` and the JSON API below. The timetable page is fetched
live once at start and again on `POST /api/reload` (optionally from a new `url`); every solve and every
scenario is verified by the independent validator.
All JSON is UTF-8. Errors: HTTP 4xx/5xx with `{"error": "<Turkish message>", "details": ["..."]}`.

## GET /api/meta  -> what the form needs
```json
{
  "source_url": "https://.../ders_programi.html",
  "fetched_at": "2026-12-02T11:31:54Z",
  "years": ["1", "2", "3", "4", "YL", "Dk"],
  "curricula": ["2024", "2021"],
  "courses": [{"id": "152112017", "code": "152112017", "name": "CALCULUS II", "year": "1",
               "sections": ["A", "B"], "ects": 5}],
  "instructors": ["Prof. Dr. ..."],
  "elective_groups": [{"name": "Teknik Seçmeli 1", "members_on_page": ["152117135"]}],
  "objectives": [{"id": "1", "label": "Önce AKTS", "order": ["ects", "prefs", "compact"]},
                 {"id": "2", "label": "Önce tercihler", "order": ["prefs", "ects", "compact"]},
                 {"id": "3", "label": "Önce sıkışık hafta", "order": ["compact", "ects", "prefs"]}],
  "days": [{"id": "Mon", "label": "Pzt"}, {"id": "Tue", "label": "Sal"}, {"id": "Wed", "label": "Çar"},
           {"id": "Thu", "label": "Per"}, {"id": "Fri", "label": "Cum"}]
}
```

## POST /api/solve  -> selection + verdict
Request (fields as in contracts/CONTRACT.md section 2, plus `objective` id):
```json
{
  "profile": {"year": 2, "curriculum": "2024", "gpa": null, "retakes": ["152112017"], "exclude": [],
              "unavailable": [{"day": "Fri", "start": "13:00", "end": "18:00"}],
              "avoid_courses": [], "avoid_instructors": [], "want_courses": [], "want_instructors": [],
              "electives": {"TEKNİK OLMAYAN SEÇMELİ": 1}, "extra_courses": []},
  "objective": "1",
  "scenarios": 3
}
```
Response 200:
```json
{
  "selection": [{"code": "152112017", "section": "B", "name": "CALCULUS II", "ects": 5, "kind": "retake",
                 "meetings": [{"day": "Wed", "start": "15:00", "end": "17:00", "room": "388"}]}],
  "not_placed": [{"code": "152114023", "reason": "..."}],
  "notes": ["..."],
  "warnings": ["Bu dönem zorunlu dersiniz yok; seçmeli seçin."],
  "score": {"courses": 8, "placed": 8, "ects": 30, "load": 30, "load_cap": 30, "prefs": 0, "days": 4,
            "gaps": 2.0},
  "verdict": {"valid": true, "violations": [], "notes": ["..."]},
  "objective": {"id": "1", "label": "Önce AKTS", "order": ["ects", "prefs", "compact"]},
  "feasible": true,
  "scenarios": [
    {"rank": 1, "label": "Senaryo 1", "selection": "<exactly the top-level selection>",
     "not_placed": "<the top-level not_placed>", "score": "<the top-level score>", "verdict": "<top-level verdict>"},
    {"rank": 2, "label": "Senaryo 2",
     "selection": [{"code": "152112017", "section": "B", "name": "CALCULUS II", "ects": 5, "kind": "retake",
                    "meetings": [{"day": "Wed", "start": "15:00", "end": "17:00", "room": "388"},
                                 {"day": "Thu", "start": "11:00", "end": "13:00", "room": "388"}]}],
     "not_placed": [{"code": "151014212", "reason": "151014212-A: load cap 30 ECTS (selection 30 + 2 > 30)"}],
     "score": {"courses": 8, "placed": 8, "ects": 30, "load": 30, "load_cap": 30, "prefs": 0, "days": 4,
               "gaps": 2.0},
     "verdict": {"valid": true, "violations": [], "notes": ["ECTS total 30, cap 30 (gpa=None)"]}}
  ]
}
```
(Example from the T2 profile with `"scenarios": 2`, lists shortened to one item. Each scenario item has
exactly the keys rank, label, selection, not_placed, score, verdict; selection, not_placed, score and
verdict have the same shape as the top-level fields.)
Field notes (v1.1): `fetched_at` is UTC ISO (`...Z`). `courses[].ects` and `meetings[].room` may be null.
`kind` is the solver's label (`retake`, `compulsory`, `elective`, `optional`). `objective` may be a string or a
number (default "1"). `feasible: false` -> `selection` is empty, the reason is in `warnings`, and
`verdict.valid` is false with no violations. A solve takes about 2 s (the validator re-reads the live page).
Errors: 400 bad JSON / bad profile / bad objective (all problems listed in `details`), 404 unknown API path or
static file, 405 wrong method, 413 body over 1 MB, 503 page unreachable (meta, solve, reload), 500 internal.
Times in responses are `HH:MM` strings (the server converts minutes). Validation of the profile uses the
tool's existing checks (tool.core.check_profile); its Turkish messages go to `details` with HTTP 400.

Scenarios (v1.2): request `scenarios` is an optional integer 1..5 (default 3; other values -> 400). The
response `scenarios` lists up to that many valid selections, best first, ranked by the same objective key:
scenario 1 is the main result (the top-level `selection`, `not_placed`, `score`, `verdict` are scenario 1,
unchanged for old clients); then the same courses in other sections; then other course sets. Every scenario
keeps all hard rules, the load cap and the floor of scenario 1 (same number of required and wanted courses)
and has its own validator `verdict` (the validator reads the page once per solve). A selection that is a
strict subset of an earlier scenario (scenario 1 minus a course) is not listed. Fewer scenarios than asked
means no more such valid selections exist. `feasible: false` -> `scenarios` is `[]`.
Wanted courses (v1.2): wanted electives and other non-compulsory wanted courses (off-term, graduate) are
placed whenever they fit (after retakes, compulsory courses and the elective quota, before the objective
order); one that cannot fit is in `not_placed` with the reason. A wanted own-year compulsory course stays a
preference (`prefs` score), as in v1.1.
The warning "Bu dönem zorunlu dersiniz yok; seçmeli seçin." is not given when the profile has
`want_courses` or `electives`.

## POST /api/reload -> re-fetch the page, or switch to another timetable page (v1.2)
Request: empty body or `{}` = re-fetch the current page; `{"url": "https://.../ders_programi.html"}` = fetch
and parse that page (for example a later term's page). Response 200:
`{"fetched_at": "2026-12-02T12:00:26Z", "source_url": "https://...", "courses": 56}`.
On success that page becomes the current timetable for `GET /api/meta` (its `source_url`), `POST /api/solve`
and the validator check of every solve (same url). On any failure the previous timetable stays in use:
400 = `url` not a string or not an `http://` / `https://` link with a host, or the page is not a timetable
(no course cards, unknown layout); 503 = page unreachable (network error or HTTP error status such as 404).
Errors are Turkish, with the technical cause in `details`. The parser's limits stay: semesters and
curricula (2024, 2021) are read as on the current page.

## Static files
`GET /` serves `web/static/index.html`; other files by path with content types .html, .css, .js, .json, .txt.
Paths outside `web/static/` get 403.

## Rules for both agents
- No new dependencies (stdlib server; frontend is plain HTML/CSS/JS, no build step, no framework).
- No images (graded zip forbids them): icons as text/Unicode or inline CSS shapes only, no SVG/PNG files.
- Font: Inter (Google Fonts link with system-ui fallback). Palette: navy + white, calm, low contrast fatigue.
- A change to this file needs a version bump and a note in your handoff.
- v1.1 (M79 side): owner moved to member A; documented `kind`, `feasible`, `score.courses/placed`, nulls,
  error codes and static files. No field removed or renamed.
- v1.2 (chief-b, decided by M40): request `scenarios`, response `scenarios`; wanted courses in the floor;
  no "no compulsory" warning when want_courses or electives are given; `POST /api/reload` takes an optional
  `url` and its response adds `source_url` and `courses`. No field removed or renamed.
