# b-tool — member B (M40), Opus 5.5 medium (runs in the b-audit pane; the audit work is done)
Writes: supplementary/tool/ (new, owned by M40), supplementary/handoffs/b-tool.md.
Task: a student-facing tool, so nobody writes JSON by hand. Assumptions already decided (do not ask again):
- UI text in Turkish (students are Turkish), code and comments in English.
- Curriculum default 2024; ask "2021?" only as a yes/no with default no.
- Uses member A's public API only: module.parser.parse(url) and module.solver.solve(timetable, profile,
  objective). Never edit supplementary/module/. Then checks the result with the validator API
  (validator.checks.validate + validator.page_reader) and prints "Doğrulandı" or the violations.
Flow of `python -m tool.ders_sec` (run from supplementary/):
1. Ask: year (1-4, YL, Dk), gpa (Enter = none), failed courses to retake (codes), passed courses (codes),
   busy times (e.g. "Cum 13-18, Pzt 9-12"), instructors to avoid (text), wanted courses, electives per group
   (list the page's groups with numbers, student types counts), objective preset:
   1) ECTS first (default) 2) preferences first 3) compact week first.
2. Validate each answer at once (unknown code -> say so and ask again); Enter accepts the default.
3. Show: chosen courses with sections, weekly table, not placed + reason, ECTS / cap, validator verdict.
4. Save profile + selection JSON to supplementary/tool/out/ (git-ignored) and print the file names.
Also: `--profile FILE` runs without questions; `ders_sec.bat` (Windows) and `ders_sec.sh` (macOS/Linux)
launchers that use the repo .venv. Keep the core logic in functions with no input()/print() so a website
can reuse them later (decision 13:38).
Done when: one interactive run and one --profile run on the live page, both with validator verdict, are in
the handoff as command + output (for the interactive run, paste the answers you typed).
