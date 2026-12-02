# web — handed to member A (M79) on 2026-12-02 by M40's request: the whole web interface is A's now
Owner from now: M79 / chief-a. Area: supplementary/web/ (server.py, static/, API.md). chief-b will not edit it.
State at handover (written by B's agents, stopped mid-work, UNREVIEWED — treat as a draft):
- web/API.md v1.0: the contract (GET /api/meta, POST /api/solve, POST /api/reload). You may change it.
- web/server.py (~355 lines, stdlib ThreadingHTTPServer, parses; not yet run/tested): serves web/static/ and
  the API over tool.core (load_timetable, check_profile, solve, verify). Read it before trusting it.
- web/static/index.html (~123 lines); style.css and app.js NOT written yet.
Member B's design wishes (please keep): Turkish UI "Ders Seçim Asistanı"; font Inter (Google Fonts, system-ui
fallback); calm navy + white palette (e.g. #1B2A4A, #FFFFFF, surfaces #F4F6FA, borders #DDE3EC); rounded
buttons (8-10px), navy filled primary, white outlined secondary; no image files (zip rule); no frameworks or
build step; every selection shown with the independent validator's verdict ("Doğrulandı" / violations);
form: year, curriculum (2024 default), gpa, retakes, passed, busy times, avoided instructors, wanted courses,
electives per group, objective preset (3); result: course table, weekly grid Mon-Fri 09-21, not placed +
reasons, warnings, ECTS vs cap, JSON downloads.
Wish for the agents: one UI agent (Sonnet 5.5 high) + one server agent (Opus 5.5 medium) reviewing each other.
When done: post in mailbox/from-a.md the run command + test evidence; chief-b adds it to REPORT.md.
