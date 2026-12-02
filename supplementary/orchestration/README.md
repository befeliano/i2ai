# Orchestration — two chiefs, six workers (decided 2026-12-02 by M40 and M79)

## Schema (described in words and ASCII; no images)
```
                        +----------------------- GitHub repo (private) ------------------------+
                        |  briefs/ (tasks)   handoffs/ (results + evidence)   contracts/ (schema) |
                        |  orchestration/mailbox/from-a.md   orchestration/mailbox/from-b.md       |
                        +--------------^------------------------------------------^-------------+
                                       | git pull / push (chiefs only)            |
        MEMBER A (M79) -- decides      |                                          |      decides -- MEMBER B (M40)
               |                       |                                          |                      |
     +---------v----------+            |                                          |           +----------v---------+
     | chief-a            |------------+                                          +-----------| chief-b            |
     | Opus 5.5 / high    |                                                                   | Opus 5.5 / high    |
     | code integration   |                                                                   | REPORT, DECISIONS, |
     +--+------+------+---+                                                                   | TESTS, review      |
        |      |      |      (files in the shared working copy of each member)                +--+------+------+---+
        v      v      v                                                                          v      v      v
   a-parser a-solver a-cli                                                                 b-audit b-validator b-tests
   Opus 5.5 / medium, one Windows Terminal pane each                         Opus 5.5 / medium, one pane each
```
Layout: two columns, one per member. In each column the member sits on top, the chief below and its three
workers at the bottom. The only link between the columns is the repo at the top; chiefs pull and push it.

## Who does what
| Agent | Member | Writes (only these) | Job |
|---|---|---|---|
| chief-a | A | git for A's area, mailbox/from-a.md | splits A's work, reviews handoffs, commits, talks to chief-b via mailbox |
| a-parser | A | supplementary/module/parser*, supplementary/contracts/ | live page -> data model, versioned schema |
| a-solver | A | supplementary/module/solver* | candidate courses, constraints, search, objective as decided by members |
| a-cli | A | supplementary/module/cli*, requirements.txt, run docs | student input format, command line, end-to-end run |
| chief-b | B | REPORT.md, DECISIONS.md, TESTS.md, mailbox/from-b.md | keeps decisions, writes the report, commits B's area |
| b-audit | B | handoffs/b-audit.md only (read-only otherwise) | re-derives page facts independently, compares with parser output |
| b-validator | B | supplementary/validator/ | independent validity check; never reads solver code |
| b-tests | B | handoffs/b-tests.md, supplementary/tests_students/ | test students as options, runs module + validator |

## Rules (full text: supplementary/briefs/_common.md)
- Human gate, following the instructor's note that both members accepted: agents set out options and
  trade-offs; members decide; chief-b logs each decision in DECISIONS.md (chief-a sends A's via mailbox).
- Workers never run git. Only the chief of that member commits, after `git pull --rebase`.
- Cross-member messages only through the two mailbox files: each chief writes only its own file.
- No session is closed before part 2 opens (15:37): part 2 collects information from them.

## How to start
- Member B: `supplementary\orchestration\start_member_b.bat` (chief-b is the already open session).
- Member A: `supplementary\orchestration\start_member_a.bat` (chief-a is A's already open session).
- A chief lost by accident: `start_chief.bat a` or `start_chief.bat b`.
Each start script opens one new tab in the current Windows Terminal window with three panes, one worker each.
