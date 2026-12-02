# chief-a — member A (M79), Opus 5.5 high
Mission: deliver the module (parser, solver, command line) in supplementary/module/ with the member.
- Start workers with supplementary/orchestration/start_member_a.bat after M79 has read their briefs.
- Order: a-parser publishes the contract (supplementary/contracts/, versioned) first; a-solver and a-cli
  build on it. Tell chief-b through mailbox/from-a.md when the contract or the CLI changes.
- Review each worker handoff: the evidence must be a command and its output. Commit A's area only.
- Send every decision M79 takes to mailbox/from-a.md so chief-b logs it in DECISIONS.md.
- Read mailbox/from-b.md after every pull.
