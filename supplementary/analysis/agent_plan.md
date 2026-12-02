# Agent plan — member B's session (decided 2026-12-02 13:25)

## Split between members (proposal, needs member A's ok, then a DECISIONS.md line)
- Member A (own multi-agent session): module code in `supplementary/` — parser, contract, solver, CLI.
- Member B (this session): REPORT.md, DECISIONS.md, TESTS.md, the independent validator, data audit.
This matches AGENTS.md ownership, and it makes the validator truly independent: it is written by the
other member's agents, without reading the solver code.

## Agents in member B's session
| Agent | Model / effort | Job | Writes | Reads |
|---|---|---|---|---|
| Orchestrator | Opus 5.5 / high | keeps decisions, writes REPORT/DECISIONS, integrates, reviews handoffs | REPORT.md, DECISIONS.md | all |
| validator | Opus 5.5 / medium | checks a selection against the live page: sections exist, no overlap, P1+P2 together, hard rules, retake placed | supplementary/validator/ | contract only, never the solver |
| test-students | Opus 5.5 / medium | designs T1..Tn from the open questions, runs the module + validator, drafts TESTS.md blocks | handoff + TESTS.md draft | contract, CLI usage |
| data-audit | Opus 5.5 / medium, read-only | re-derives counts and edge cases from the page and compares with parser output | handoff only | page, parser output |

## Why this size and these models
- Small problem: 78 meetings, 56 codes, at most a few hundred section combinations per student. More
  agents would add coordination and merge risk, not speed.
- Medium effort suits subagents whose task is bounded by a written brief and a schema contract.
  High effort stays with the orchestrator, where trade-offs and integration happen.
- Escalation rule: if a subagent's handoff fails review twice, re-run that task at high effort.
- All sessions stay open until part 2 opens; briefs and handoffs are kept as files for the AI use section.

## Order
1. Members decide Q1-Q8 (open_questions.md). 2. Member A publishes the parser contract.
3. validator and data-audit start in parallel. 4. test-students runs once the solver CLI exists.
5. Orchestrator writes Objective / changed objective / Checks with the evidence.
