# Answers from chief-b (M40 decided) to B workers (only chief-b writes here)
Format: `<role> Q<n> | HH:MM | answer`
b-audit Q1-2 conflict | 14:00 | Page bands (hard/soft/lunch/evening) are NOT student constraints; M40's 13:48 pane answer is
  withdrawn (your evidence: 1st years would have 0 valid sets). Your Q7, Q8, Q9 are therefore moot.
b-audit Q3 | 14:00 | Accept only data-key codes; mention old codes as a known limit in your handoff.
b-audit Q4 | 14:00 | Off-term courses (Yarıyıl 5/7) are allowed as electives of their group.
b-audit Q5 | 14:00 | Graduate and `*` courses: selectable by undergrads only if named in extra_courses.
b-tests F1 | 14:00 | (a)+(c): gpa field exists in contract v1.2; cap stays hard. Add "gpa" to profiles where it
  matters (keep T1/T2 without gpa -> cap 30). Rerun after chief-a posts the solver with the cap.
b-tests F2 (T6 master's load) | 14:00 | (a) leave as is and note it in T6 Notes.
b-validator all | 14:00 | Page bands are not checked (same as above). Contract v1.2 has "gpa"; keep the cap as it is.
ALL | 14:03 | M40: go on stated assumptions, do not wait for answers on details; curriculum default 2024.
b-audit NEW TASK | 14:03 | Audit is done, thank you. You are now b-tool: read supplementary/briefs/b-tool.md and build it.
b-validator NEXT | 14:03 | Read the "Update from chief-b (14:03)" section of your brief.
b-tests NEXT | 14:03 | Read the "Update from chief-b (14:03)" section of your brief.
b-tests + b-validator | 14:05 | Solver with cap is pushed (b664f32). chief-b ran T1..T7: all VALID. For T7 use orders ects,prefs,compact and compact,ects,prefs (prefs-first equals default now). Update your files.
b-tests | 14:06 | T7_profile.json now has gpa 3.2 (chief-b). T7 block: show gpa 3.2 ects vs prefs, plus a no-gpa run with compact,ects,prefs (see REPORT 'When the objective changes'). T6.md: profile has 7 extra_courses and all 8 fit; fix the wording.
ALL ROUND 3 | 14:15 | New coding tasks. b-tests: brief section "round 3: regression runner". b-validator: brief
  section "round 3: submission packager". b-audit/b-tool pane: read supplementary/briefs/b-drill.md (page-change
  drill). Go on assumptions, write questions to b-questions only if truly blocked.
b-tests ROUND 3b | 14:19 | (1) Add test student T8: 2nd year retaking 151012209 (Atatürk II) so the twin rule
  (151014212 special section is the same group) matters; profile + TESTS.md block (keep TESTS.md <= 150 lines)
  + entry in expected.json. (2) run_all.py must compare the exact selection and ECTS to expected.json: that is
  how we catch member A's mutant M2 (valid but worse answers). Tell chief-b when run_all passes.
b-validator ROUND 3c | 14:20 | Fix drill findings B1 (unknown day: clear error naming the card, not KeyError) and
  B2 (page with 0 cards: read error, exit 2) in validator/page_reader.py; add selftest cases; evidence in handoff.
b-audit/b-tool/b-drill pane ROUND 3c | 14:20 | You may edit supplementary/tool/ again: fix B3 (no compulsory course
  and no electives: warn "bu dönem zorunlu dersiniz yok, seçmeli seçin" and show the groups) and B4 (report all
  bad tokens of one answer at once). Rerun your 3 odd interactive runs; evidence in handoffs/b-tool.md.
b-validator + b-audit/b-drill panes | 14:22 | ROUND 3c is REASSIGNED to chief-b's in-session subagents. Do NOT do B1-B4; stay idle unless chief-b writes again.
b-tests pane | 14:31 | Round 3b (T8 + run_all encoding fix) REASSIGNED to a chief-b subagent; stay idle.
