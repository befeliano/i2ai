# b-validator — member B (M40), Opus 5.5 medium
Writes: supplementary/validator/, supplementary/handoffs/b-validator.md.
Must NOT read supplementary/module/solver* (independence is the point). May read the parser contract.
Task: a checker that takes a selection (codes + sections) and a student input, re-reads the live page and
says valid / invalid with reasons.
Ask M40 which checks count (options): section exists on the page; no two meetings overlap (minute level);
P1+P2 of a split section both present; one section per course; retake placed; unavailable hours avoided;
unwanted courses/instructors absent; load cap; equivalent courses not doubled (Turkish II vs special).
Until the contract exists, draft against page_analysis.md and keep the reading layer small and replaceable.
Done when: it rejects hand-made invalid selections and accepts a valid one (evidence in handoff).

## Update from chief-b (13:51) — M40 decided, start building
- Contract ready: supplementary/contracts/CONTRACT.md (v1.1). Selection JSON section 3, profile section 2.
- Checks that count (all): section exists on the live page; no two meetings overlap (minute level); P1+P2 of a
  split section both present; one section per course; retake placed; unavailable hours kept free; no unwanted
  course or instructor; equivalent twins not both taken (Turkish II / special, Atatürk II / special).
- Still do NOT read supplementary/module/solver*. You may use module/parser only if you also keep your own
  minimal reader, or say clearly in the handoff that you reuse it (independence trade-off: ask M40).
- Evidence: run it on the outputs of `python -m module.cli --profile examples/*.json --json` (run from
  supplementary/) and on hand-made invalid selections.

## Update from chief-b (13:55) — next steps
- Decided by M40: Q9 = rotation partners count, TBD never matches (keep as is). Extra check: codes in the
  profile's "exclude" must be absent (add it + a selftest case). Stated meetings/ECTS vs page: not checked.
- Cap/twin mismatch was sent to chief-a (contract v1.2 with "gpa" requested). Keep reading "gpa" if present.
- Then validate every test student's CLI output from b-tests (supplementary/data/raw/T*_sel.json) and put
  each verdict (command + output) in your handoff.

## Update from chief-b (14:03) — next steps
1. Expose a function the tool can call: validate_selection(selection_doc: dict, profile: dict, url|meetings)
   -> verdict dict (same as validate.py prints). Keep validate.py using it. Add a selftest case for it.
2. When chief-a posts the solver with the load cap (watch mailbox/from-a.md after chief-b's pull), validate
   the outputs of all T1..T7 again (b-tests runs them) and put the verdict table in your handoff.

## Update from chief-b (14:15) — round 3: submission packager (code)
Write supplementary/tools/make_zip.py (stdlib only), run from the repo root:
- Pre-checks, each prints ok/FAIL: line limits of REPORT/TESTS/DECISIONS (same rules as check_limits.sh);
  REPORT line 1 is "# pair10_teamCluster"; the 13 "## " headings exist in the exact order and names;
  no image files (png/jpg/jpeg/gif/svg/webp/bmp); no file contains an email address or the strings in an
  optional git-ignored file supplementary/tools/private_words.txt (one word per line; members fill it).
- Builds pair10_teamCluster.zip (folder pair10_teamCluster/ inside) from git-tracked files only
  (git ls-files), leaving out .venv, __pycache__, data/raw, tool/out, .git, *.zip, *.pdf.
- --dry-run lists what would go in. Refuse to build if any pre-check fails.
Do not create the real zip yet (Part 2 may change the rules); show a --dry-run in the handoff.
