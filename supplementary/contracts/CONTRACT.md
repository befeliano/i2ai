# Contract v1.3 — pair10_teamCluster (owner: chief-a / M79; changes only with a version bump + mailbox note)

Three JSON shapes. Times are minutes from midnight (int). Days: "Mon" "Tue" "Wed" "Thu" "Fri".
All text is Unicode NFC, original case from the card face / tooltip (not the lower-cased data-* text).

## 1. Timetable (parser output: `parse(url) -> dict`, also `python -m module.parser URL` prints it)
```json
{
  "schema_version": "1.3",
  "source_url": "https://.../ders_programi.html",
  "fetched_at": "2026-12-02T13:45:00Z",
  "courses": [
    {
      "id": "152112017",                 // unique; equals code, except code "*" -> "*@<year>"
      "code": "152112017",
      "name": "CALCULUS II",
      "year": "1",                       // data-sinif: "1".."4", "YL", "Dk"
      "curricula": {                     // per tooltip template; a key is absent if the page lacks it
        "2024": {"type": "compulsory", "group": "CALCULUS II", "semester": 2, "credit": null, "ects": 6,
                 "theory": 4, "practice": 0},
        "2021": {"type": "compulsory", "group": "...", "semester": 2, "credit": 4, "ects": 6,
                 "theory": 4, "practice": 0}
      },
      "elective_groups": [],             // e.g. ["Teknik Seçmeli 1", "Teknik Seçmeli B"]
      "sections": [
        {
          "section": "A",                // "A-P1"/"A-P2" collapse into section "A"
          "instructors": ["Prof. Dr. ..."],
          "instructor_external": false,
          "instructor_tbd": false,
          "rotation_with": [],           // other instructors when data-rotation-with is set
          "meetings": [
            {"key": "152112017-A-P1", "day": "Wed", "start": 780, "end": 960, "room": "386"},
            {"key": "152112017-A-P2", "day": "Thu", "start": 540, "end": 720, "room": "386"}
          ]
        }
      ]
    }
  ],
  "elective_group_members": {"Teknik Seçmeli 1": ["152114xxx", "..."]},   // from SECMELI_GRUPLARI
  "blocked": [{"name": "Dekanlık Kararı (Lisans)", "day": "Mon", "start": 960, "end": 1080, "kind": "hard"}],
  "warnings": []                          // v1.3: data-quality messages (strings); [] on the live page
}
```
v1.1 (additive): `blocked` kind also "lunch"/"evening"/"soft"; optional `target` field. `*` courses have
no curriculum data (ects unknown -> null).
`blocked` is informational only (decision 13:45: overlays do not constrain students).
v1.3 (additive): top-level `warnings` (list of strings), the parser does not stop for them:
- a course in a year 1-4 column, code not `*`, with empty `curricula` (tooltip missing);
- sections of one course with different split-part sets (e.g. B-P1 without B-P2).
- a section whose split parts are not P1..Pn in sequence with n >= 2 (e.g. only P1, or only P2).
`parse()` / `parse_html()` raise ValueError("no course cards found on the page") when the page has no
`div.course-card`. A bad card (unknown key or day) still raises ValueError (fail-fast, M79 decision).
Section 3 selection keeps its own schema_version ("1.2", written by the solver).

## 2. Student profile (CLI input file, JSON)
```json
{
  "year": 2,                              // 1-4, or "YL"/"Dk"
  "curriculum": "2024",                   // "2024" | "2021"
  "gpa": 3.2,                             // float 0.00-4.00 or null; optional, missing = null
  "retakes": ["152112017"],               // failed lower-year course codes: hard, always placed
  "exclude": [],                          // codes already passed / not to be offered
  "unavailable": [{"day": "Fri", "start": "09:00", "end": "18:00"}],   // hard
  "avoid_courses": [], "avoid_instructors": [],                         // hard (substring, case-insensitive)
  "want_courses": [], "want_instructors": [],                           // soft: preference score
  "electives": {"Teknik Seçmeli 1": 1},   // how many to take per group; missing = 0
  "extra_courses": []                     // any other code the student wants considered (soft)
}
```

v1.2 (additive): optional profile `gpa`; timetable shape unchanged (only schema_version "1.2").
Load cap (hard): 30 ECTS; 45 if gpa >= 3.00; gpa null/missing -> 30. A course with ects null counts its
T+U hours (theory + practice). Same curriculum group = one course (equivalent courses never both taken).
gpa that is not a number or is outside 0.00-4.00 is an input error.

## 3. Selection (solver/CLI output, JSON; `--json` / `--out`)
```json
{
  "schema_version": "1.2",
  "objective": ["ects", "prefs", "compact"],
  "selection": [{"code": "152112017", "section": "B", "name": "CALCULUS II", "ects": 5,
                 "kind": "retake",        // "retake" | "compulsory" | "elective" | "optional"
                 "meetings": [{"day": "Wed", "start": 900, "end": 1020}, {"day": "Thu", "start": 660, "end": 780}]}],
  "not_placed": [{"code": "152114012", "reason": "152114012-A clashes with 152114023-B (Thu 13:00-16:00)"}],
  "score": {"courses": 9,                 // all chosen courses
            "placed": 9,                  // chosen courses that are not "optional" (required floor)
            "ects": 33, "load": 33,       // ECTS sum; load = ECTS, or T+U hours where ects is null
            "load_cap": 45, "prefs": 0,   // cap applied (30 / 45); preferences met
            "days": 4, "gaps": 5.0},      // campus days; idle hours between meetings (float)
  "feasible": true,
  "notes": [],                            // top-level strings: equivalences, cap, ignored codes, ...
  "load_cap": 45,                         // same as score.load_cap
  "search": {"exact": true, "pruning": true, "slots": 10, "nodes": 810, "complete_assignments": 100,
             "pruned": 254}
}
```
`selection[].ects` is the course's load (ECTS, or T+U hours if the page gives no ECTS). `notes` is one list for
the whole result, not per item. v1.2: schema_version "1.2"; `kind`, `score.courses/placed/load/load_cap`,
`notes`, `load_cap`, `search` added (all additive).
The validator needs only `selection[].code` + `selection[].section` plus the profile; the rest is explanation.
