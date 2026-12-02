# b-audit handoff — 2026-12-02 19:47 (part 2 step 2, after class)
Status: done
Session note: this is a FRESH session that reconstructs the b-audit role; the original in-class session
(b-audit, then b-tool, then b-drill) could not be resumed. Context was rebuilt from AGENTS.md, the briefs,
the old handoffs (b-audit, b-drill), agent-reports/in-class/pair10_teamCluster_claude-code-2.md, DECISIONS.md,
supplementary/tr/devir-raporu-M79.md, mailbox/from-a.md (19:07-19:21), handoffs/a-solver.md, module/baseline.py.
The in-class audit handoff (13:55, page audit D1-D5, A1-A4, 0 parser mismatches) is superseded by this file;
its content is preserved in the in-class report above and in the git history.

Done: appended 11 lines to DECISIONS.md (lines 74-84; lines 1-73 untouched, append-only), authorised by
the lead for this task.
- 18:57 Other topics: work split sequential, M79 first then M40 (M79 decision, devir-raporu 2b).
- 19:07 Checks x5: assignment baseline (our courses, code order, page section order, first clash-free; wishes
  ignored); stronger baseline (retake + own-year compulsory + elective quota, no wish; ECTS cap kept, drops
  listed); both scored by our objective, run through the validator, invalid marked INVALID (M79; time = the
  mailbox line that reported them; a-solver.md says "19:0x", no exact minute in any source).
- 19:45 Other topics x3: extra time M79 about 2 h, M40 about 2 h (members' statement to the lead); why (1)
  the baseline comparison was possible only after class because part 2 step 1 froze the code; why (2) updating
  TESTS/REPORT/DECISIONS and the final agent reports.
- 19:45 AI use x2: M40's after-class setup (lead + b-tests, b-validator, b-audit, Opus 5.5 medium) and the
  cross-review of each worker's output.
Column 2: "Other topics" for time and split, because REPORT.md has no "## After the class" heading yet
(grep at 19:45: the 13 part-1 headings only). Append-only, so the lines stay valid if that heading is added.

Claim: DECISIONS.md is 84/100 lines, no line over 120 characters, every new line has the 5 fields.
Review item "DECISIONS.md:38 has 6 fields" (handoffs/review.md fix 4): STILL TRUE. Line 38 is
`... | accept only data-key codes | simpler | chief-b*` (6 fields); it is the only line with != 5 fields.
Not rewritten (append-only). The other part of fix 4 (lines 41-44 at 13:56 after 13:59 lines) also still holds.
Also still true: line 40 has the Turkish word "Yarıyıl" (review MINOR).

Evidence (repo root, Git Bash):
```
$ wc -l DECISIONS.md                                   -> 84 DECISIONS.md
$ awk 'length($0)>120{print "LONG", NR}' DECISIONS.md  -> (no output)
$ awk -F' [|] ' 'NF!=5{print "fields", NR, NF}' DECISIONS.md   -> fields 38 6
$ bash supplementary/tools/check_limits.sh | tail -3
ok REPORT.md: 231/250 lines
ok TESTS.md: 78/150 lines
ok DECISIONS.md: 84/100 lines
```

Open questions for the member:
1. Line 38 (6 fields): a) leave as is; b) add a correcting line (costs 1 line, e.g. "Input | line 38 format |
   read 'simpler' as the reason, 'chief-b*' as who"); c) members edit line 38 in place despite append-only.
2. If REPORT gets "## After the class", should later lines name that section? (old lines stay as they are.)
3. The 2 h / 2 h figures are the members' statement; change them by adding a line if the real time differs.

Decisions taken: none by members in this round (all lines record decisions already made by M79/M40).
Next: wait for the lead (review of another worker's output, then the end-of-work report).

## Review of b-tests (part 2) — 2026-12-02 19:52, read-only
Scope: TESTS.md (111 lines) after b-tests' edit. Verdict: no BLOCKER, no MAJOR; 4 MINOR, all optional.
Checked:
- Every block T1-T8 has `Baseline:` + `Scores:` right after its Selection lines (8 + 8 lines; T7 covers a-d).
- Baselines are code-section, one per course; scores use our objective (named per block; T7 per run).
- `git diff -- TESTS.md`: only added lines (Baseline/Scores), no existing line changed or removed.
- Limits: 111/150 lines, longest line 115 chars (awk length > 115 -> none). No member or instructor name
  (T5 keeps the placeholder `<surname on the 152114012-A card>`; grep for the surname -> no hit).
- Against the tool, fresh run 19:48 (from supplementary/, PYTHONUTF8=1, ../.venv/Scripts/python):
  `-m module.baseline --all tests_students --compact` exit 0 and the full run (data/raw/baudit_full.txt), plus the
  single runs T7b (`--profile tests_students/T7_profile.json --objective prefs,ects,compact`) and T7d
  (`--profile tests_students/T7_nogpa_profile.json --objective compact,ects,prefs`).
  Every Baseline list, every ours/baseline score and every required-baseline score/verdict in TESTS.md matches:
  T3 baseline 023-A/027-A, gaps 1.0 vs 2.0; required 28 ECTS, 5 days, valid no (152116028-A Fri 14-16).
  T5 baseline 023-A, gaps 5.0 vs 9.0; required 27 ECTS, valid no (avoided instructor teaches 152114012-A).
  T7b 32/1/4/5.0 equal, required (30, 1, 4, 7.0) ours better on placed; T7d 28/0/3/5.0 equal, required
  ours better on days. T8 29/0/4/2.0 equal, required 27 ECTS ours better on ects, valid.
Findings:
1. MINOR TESTS.md:33-34 (T3): the tool's verdict "baseline better on placed, but INVALID" is shortened; the
   reader does not see that the required baseline wins on the first key before it is ruled out. Replace with:
   `           days 4, gaps 2.0): ours better on gaps. Required baseline: 7 courses, 28 ECTS, better on placed`
   `           but INVALID (152116028-A is on Friday, in unavailable hours).`
2. MINOR TESTS.md:60-61 (T5): the verdict is missing ("ours better on ects, but INVALID"). Replace with:
   `           days 4, gaps 9.0): ours better on gaps. Required baseline: 27 ECTS, ours better on ects; INVALID`
   `           (keeps 152114012-A, the avoided instructor).`
3. MINOR TESTS.md:1 (T1 title, unchanged line): "no preferences (baseline)" now clashes with the part 2 word
   "Baseline". Optional replacement: `## T1: 2nd-year, 2024 curriculum, no preferences (reference student)`.
4. MINOR TESTS.md:72 (T6): "Ours (load 9, ...)" while the tool prints "ects 9". Correct (YL counts class hours,
   as Selection line 69 says); keep it, but REPORT Checks should use the same word if it quotes T6.
Not a finding: T7 Baseline is given as "Common + per-run additions" (lines 89-91); each course still appears
as code-section, and the line states the baseline equals the selection in all four runs (tool agrees).

## Fixes from b-validator's review (lead decision, 19:5x)
Lines 74-84 were not committed, so the lead allowed in-place edits; lines 1-73 checked byte-identical (cmp).
Applied b-validator findings 1-4 verbatim: lines 74, 80, 81, 82 now use section "After the class" (REPORT.md:209
has that heading); line 80 "extra time taken", 81 "baseline task given only in part 2", 82 "update TESTS, REPORT,
DECISIONS; final reports". Finding 5: lines 77-78 "stronger baseline" -> "required baseline" (REPORT's term).
Known, left as is (committed lines): line 38 has 6 fields; lines 41-44 (13:56) come after 13:59 lines.
Evidence: wc -l -> 84; awk length>120 -> none; awk -F' [|] ' NF!=5 -> only "fields 38 6";
check_limits.sh -> ok DECISIONS.md: 84/100 lines.
