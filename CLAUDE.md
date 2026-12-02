@AGENTS.md

# Claude Code specifics
- Prefer plan mode for anything touching the objective, the parser contract or the validator.
- Subagents: fresh, read-only subagent for exploration (page structure, reviews); keep the main
  context clean. Briefs and handoffs go to `supplementary/briefs/` and `supplementary/handoffs/`.
- Do not close agent sessions until part 2 of the assignment opens: part 2 collects information
  from them. Name sessions (`claude -n <name>`) so they can be resumed.
- Log every AI use (purpose, part, how verified) so the "AI use" section of REPORT.md can be written.
- Personal overrides go in `CLAUDE.local.md` (git-ignored).
