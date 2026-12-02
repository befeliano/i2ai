# b-drill — member B (M40), Opus 5.5 medium (runs in the b-audit/b-tool pane, round 3)
Writes: supplementary/handoffs/b-drill.md, scratch in supplementary/data/raw/drill/ (git-ignored).
Never edit supplementary/module/ (member A's) or tool/validator code; report problems to chief-b.
Task: "the page may change later" drill. Save the live page to data/raw/drill/page.html, then make mutated
copies and run each through the module (module.parser.parse_html + solver.solve), the validator
(page_reader.parse on the same HTML) and the tool (`--profile` with --url pointing at a file:// copy if the
tool supports it; otherwise skip the tool). Mutations, one file each:
 1 a new section C added to a 2nd-year course; 2 a card's time moved by 1 hour; 3 a tooltip removed;
 4 a new course code; 5 data-min-in on another card; 6 card order shuffled; 7 one card deleted;
 8 an elective group renamed; 9 empty page body; 10 a card with an unknown day name.
For each: does it run, is the result still valid, is the error message clear? Table in the handoff with the
command + output per case, and a short list "issues for member A" (chief-b forwards them).
Also do 3 interactive tool runs with odd answers (empty input, wrong code, "Cum 18-13") and record them.
