# pair10_teamCluster
## AI use
Draft log, kept up to date as we work (purpose · part · how verified).
- Claude Code (Claude Opus 5.5, high effort), orchestrator session of member B.
  - Read the assignment and split it into settled facts and open design questions. Part: Problem design.
    Verification: TODO, both members re-read the brief against supplementary/analysis/open_questions.md.
  - Downloaded the live page once and profiled its HTML (card attributes, tooltips, overlays, script data).
    Part: Data. Verification: TODO, re-count with the parser and spot-check cards in a browser.
  - Enumerated section combinations per semester to test whether retakes can always fit. Part: Objective.
    Verified: TODO (independent validator, see Checks).
- Planned agent setup: orchestrator (Opus 5.5 high) + 3 subagents (Opus 5.5 medium); see
  supplementary/analysis/agent_plan.md. Member A runs a separate multi-agent session for the module code.

## Problem design
Draft. The page is the output of a department scheduler (a genetic algorithm): every course section already
has a fixed day, time and room. Our module does not schedule rooms; it chooses, for one student, which
courses to take and which section of each, so that the student's weekly plan is valid and as good as
possible by an objective we define.
- Input: the timetable link (fetched live on every run) + one student's profile and preferences.
- Pipeline: fetch page -> parse cards into sections and meetings -> build the student's candidate courses
  (year, curriculum, retakes, wanted electives) -> apply hard constraints -> search all section
  combinations (the space is small: at most a few hundred per semester) -> rank by the objective.
- Output: course codes and sections, plus the reason for each choice and what could not be placed.
- Hard rules fixed so far: no two chosen meetings overlap in time; a single failed lower-year course
  must be placed; graduate sections are kept in the data but ranked low.

## Questions your design answers
TODO (examples to confirm: "Which sections should I take as a 2nd-year 2024-curriculum student?",
"Can I keep Fridays free?", "Can I retake Calculus II without losing a 2nd-year course?").

## Project structure
Planned layout (final tree written at the end):
```
REPORT.md, TESTS.md, DECISIONS.md   graded documents (limits checked by supplementary/tools)
AGENTS.md, CLAUDE.md                shared rules for every agent and member
supplementary/
  analysis/    page profile, open questions, agent plan (pre-processing)
  contracts/   parser output schema (versioned)
  briefs/      task brief per subagent;  handoffs/  report per subagent (claim + evidence)
  tools/       check_limits.sh and other helper scripts
  tr/          Turkish notes
```

## Functions
TODO

## Input
TODO (to be decided: format and fields; see open_questions.md Q3).

## Objective
TODO (not decided yet; options in supplementary/analysis/open_questions.md Q1).

## When the objective changes
TODO

## Data
Draft, from profiling the live page on 2026-12-02 (details: supplementary/analysis/page_analysis.md).
- One HTML file; no API or JSON. Each section meeting is a `div.course-card` with data attributes:
  `data-key` (code-section, e.g. 152112006-A; split courses add -P1/-P2), `data-sinif` (1-4, YL, Dk),
  `data-orig-day`, `data-orig-time` (start hour), `data-span` (hours), optional `data-min-in` and
  `data-min-len` (minute offsets), `data-hoca`, `data-hoca-ext`, `data-rotation-with`, `data-grup`.
- A tooltip table per card gives, per curriculum (2021 and 2024 templates): type (compulsory/elective),
  requirement group, semester number, credits, ECTS, and theory + lab hours.
- Page-wide: time overlays (lunch, evening, hard rules such as a dean's 16:00-18:00 block) and a script
  object `SECMELI_GRUPLARI` listing which course codes count for each elective group.
- 78 meetings, 55 codes (56 courses: `*` is two): 1st yr 21, 2nd 16, 3rd 15, 4th 13, master's 8, PhD 5 meetings.
- Difficulties found: two curricula with different rules for the same course; one section may have two
  meetings (Calculus II P1+P2); a course with code `*`; Turkish lower-casing (I/İ) in attributes;
  "special" sections of the same requirement (Turkish II and its special section); TBD and rotating
  instructors; minute-level start times; a base64 image inflating the page to ~700 KB.

## How to run it
TODO

## Checks
TODO (planned: an independent validator, written without reading the solver code, re-checks every
selection against the live page: no overlaps, sections exist, hard constraints and retakes respected).

## Sources
TODO (no outside code used so far).

## Other topics
- Pre-processing finding: for six cases a single retake cannot fit next to the full set of own-year
  compulsory sections (e.g. a 2nd-year student retaking Calculus II). The design must say which own-year
  course gives way; see open_questions.md Q8.
