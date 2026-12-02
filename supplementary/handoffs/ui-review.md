# ui-review handoff
Status: done. No blocking issues found; no files changed in web/static/.
Fixes: none needed.

## Claim
app.js, router.js, toast.js parse; every id the JS looks up exists in index.html or is created by JS; the
server serves all static files and the JS reads only response fields that exist; static rules hold.

## Evidence
1. Syntax: node not installed; esprima 4 (ES2017) installed in the repo .venv. router.js, toast.js and the
   inline script in index.html parse as-is. app.js fails only on `??` (ES2020, line 276 etc.), which esprima
   does not support; with `??`/`?.` masked, app.js parses OK. `??` is valid in all current browsers.
2. Ids: every `$("...")` / getElementById / querySelector id in the 3 files is in index.html, except
   `tab-<k>`, `sec-weekly`, `sec-scenarios`, `sec-notplaced` (created by app.js before use) and class
   `busy-row` (created by app.js line 89). Picker ids p-/c-want, retakes, passed, avoid all exist.
   Script order in index.html: toast.js, router.js, app.js (ui-logic request 1 is done).
3. Server: `python -X utf8 -m web.server --port 8031` from supplementary/. GET / , app.js, router.js,
   toast.js, style.css, assets/esoguLogo.png, /api/meta: all 200 with right content types.
   POST /api/solve (T2_profile.json, objective "1", scenarios 3): HTTP 200, keys feasible, not_placed,
   notes, objective, scenarios, score, selection, verdict, warnings; feasible true, 8 courses, 3 scenarios
   each with rank/label/selection/not_placed/score/verdict, all verdict.valid true. Fields app.js reads
   (sc.selection/score/verdict/not_placed, score.ects/load_cap/days/gaps/prefs, s.code/section/name/ects/
   kind/meetings, meeting day/start/end/room, r.notes/warnings/feasible, meta.courses/curricula/
   elective_groups/fetched_at/instructors/objectives/source_url/years) all exist. Server stopped.
4. Rules: no image tag and no `data:image` in index.html (logo img is created in router.js initLogo, with a
   text fallback on error); no emojis in any static file; no `alert(`; no e-mail addresses or personal names.

## Left for the member
- assets/esoguLogo.png is a PNG file inside web/static/. AGENTS.md says "No images anywhere" and API.md says
  "no SVG/PNG files"; the brief allows a JS-created logo, but the member should decide whether this file may
  be in the graded zip (the UI falls back to the text "ESOGU" if it is missing).
- Not checked: visual layout in a real browser (no browser run in this review).
