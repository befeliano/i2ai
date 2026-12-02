# Web API contract v1.0 (owner: chief-b / M40) — the only link between web-ui and web-bridge

Server: `python -m web.server` from `supplementary/` (stdlib only: http.server + json), default
http://127.0.0.1:8000. It serves `web/static/` at `/` and the JSON API below. The timetable page is fetched
live once at start and again on `POST /api/reload`; every solve is verified by the independent validator.
All JSON is UTF-8. Errors: HTTP 4xx/5xx with `{"error": "<Turkish message>", "details": ["..."]}`.

## GET /api/meta  -> what the form needs
```json
{
  "source_url": "https://.../ders_programi.html",
  "fetched_at": "2026-12-02T14:30:00+03:00",
  "years": ["1", "2", "3", "4", "YL", "Dk"],
  "curricula": ["2024", "2021"],
  "courses": [{"id": "152112017", "code": "152112017", "name": "CALCULUS II", "year": "1",
               "sections": ["A", "B"], "ects": 5}],
  "instructors": ["Prof. Dr. ..."],
  "elective_groups": [{"name": "TEKNİK SEÇMELİ A", "members_on_page": ["152118003", "..."]}],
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
  "objective": "1"
}
```
Response 200:
```json
{
  "selection": [{"code": "152112017", "section": "B", "name": "CALCULUS II", "ects": 5,
                 "meetings": [{"day": "Wed", "start": "15:00", "end": "17:00", "room": "386"}]}],
  "not_placed": [{"code": "152114023", "reason": "..."}],
  "notes": ["..."],
  "warnings": ["Bu dönem zorunlu dersiniz yok; seçmeli seçin."],
  "score": {"ects": 30, "load": 30, "load_cap": 30, "prefs": 0, "days": 4, "gaps": 2.0},
  "verdict": {"valid": true, "violations": [], "notes": ["..."]},
  "objective": {"id": "1", "label": "Önce AKTS", "order": ["ects", "prefs", "compact"]}
}
```
Times in responses are `HH:MM` strings (the server converts minutes). Validation of the profile uses the
tool's existing checks (tool.core.check_profile); its Turkish messages go to `details` with HTTP 400.

## POST /api/reload -> `{"fetched_at": "..."}` (re-fetch the live page)

## Rules for both agents
- No new dependencies (stdlib server; frontend is plain HTML/CSS/JS, no build step, no framework).
- No images (graded zip forbids them): icons as text/Unicode or inline CSS shapes only, no SVG/PNG files.
- Font: Inter (Google Fonts link with system-ui fallback). Palette: navy + white, calm, low contrast fatigue.
- A change to this file needs a version bump and a note in your handoff.
