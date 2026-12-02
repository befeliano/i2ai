# web UI v2 — tasks for member A (M79), from M40 via chief-b, 2026-12-02 ~14:50
Style: keep M79's timetable-page look (M40 agreed). Goal: premium and very user-friendly. UI only:
web/static/* is yours; backend (server.py, API.md, solver) is being changed by chief-b now -> API v1.2.

1. Scenarios (main new feature). POST /api/solve returns "scenarios": [{rank, label "Senaryo 1", selection,
   not_placed, score, verdict}, ...] (up to 3; scenario 1 = today's top-level result). Under the
   "Haftalık program" heading show tabs or a segmented control "Senaryo 1 | Senaryo 2 | Senaryo 3"; switching
   swaps the weekly grid, course table, score and verdict like turning a page (smooth, no reload). Show per
   scenario a one-line diff vs scenario 1 (e.g. "152114015 A->B, 152116026 B->A") and its ECTS/days/gaps.
   Send "scenarios": 3 in the request. Until v1.2 lands, hide the tabs when the field is missing.
2. Wanted courses are now always placed (backend). Label the field clearly: "İstediğim dersler (kesin
   yerleşir)"; electives per group stay as counts.
3. Premium / friendly: progressive form (sensible defaults, collapsed advanced section: gpa, avoid
   instructors, passed courses), inline validation messages near fields, searchable course picker with code +
   name, keyboard friendly, visible loading state (skeleton or spinner) during solve, empty state text,
   clear success/invalid verdict banner, sticky summary (ECTS / cap, days, gaps), print-friendly weekly grid
   (@media print), responsive to phones, sufficient contrast, no image files, no external JS libraries.
4. Errors: 400 shows the Turkish details list next to the form; 503 offers a "Tekrar dene" button.
Evidence when done (mailbox/from-a.md): browser screenshot NOT committed (no images in the zip); instead
list what you checked; node --check app.js; one end-to-end run against the server with T2 and scenarios.

## Additions (M40, ~14:55)
5. No emojis anywhere in the UI: replace flags/legend icons with text badges or CSS shapes.
6. Wider layout: use the screen width (container ~1440-1600 px; form and results side by side on wide screens;
   weekly grid wide enough for full course names); stay responsive on phones.

7. Timetable link field at the top (prefilled with /api/meta source_url) + "Yükle" -> POST /api/reload {"url"}.
   Errors keep the old timetable. Lets a student use a future (e.g. 2027-28) page without code changes.
