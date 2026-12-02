# ui-logic handoff — 15:45
Status: done (pending ui-design final index.html check)
Done: supplementary/web/static/router.js (hash routes, active nav, drawer, panel anchors, logo loader),
  toast.js (window.Toast.success/info/error per DOM contract v1), app.js ported (toasts, scenario slide classes,
  ids sec-scenarios / sec-weekly / sec-notplaced, scenarios: 3, all old features kept).
Claim: every id used by app.js exists in the ui-design contract.
Evidence: server run on port 8022: / and /api/meta, /api/solve (scenarios 3) fetched; node is not installed, so
  no node --check.
Open questions for the member: none.
Decisions taken: none.
Requests to ui-design:
1. index.html has only <script src="app.js">. Please add before it: <script src="toast.js"></script> and
   <script src="router.js"></script>. WORKAROUND in place: app.js loads them itself if window.Toast / window.Router
   are missing (so both ways work).
Next: none.
