## T1: 2nd-year, 2024 curriculum, no preferences (baseline)
Input:     tests_students/T1_profile.json: year 2, curriculum 2024, no gpa (cap 30), every list empty.
Selection: 151014212-A 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114023-A 152114024-A.
           8 courses, 29 ECTS, 4 days, 5 idle h. Not placed: 152114021 (load cap). Validator: VALID.
Baseline:  151014212-A 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114023-A 152114024-A.
Scores:    objective ects,prefs,compact. Ours (ects 29, prefs 0, days 4, gaps 5.0), baseline (ects 29, prefs 0,
           days 4, gaps 5.0): equal on every key. Required baseline: 27 ECTS, ours better on ects; valid.
Notes:     The full own-year set is 33 ECTS, over the 30 cap. ECTS values are 2, 4, 5, 6, so 30 cannot be
           hit exactly; 29 is the most, reached by leaving out 152114021 (4 ECTS). Before the cap, hand
           enumeration found 16 clash-free combinations, all with 4 days and 6 idle h, so the tie-break
           (fewest meetings after 17:00, then code) decides between equal answers.

## T2: 2nd-year, 2024, retaking Calculus II (forced trade-off)
Input:     tests_students/T2_profile.json: as T1 plus retakes ["152112017"].
Selection: 152112017-B 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114021-A 152114024-B.
           30 ECTS, 4 days, 2 idle h. Not placed: 152114023 (clashes), 151014212 (load cap).
           Validator: VALID (overlap, P1+P2 of 152112017-B, retake placed, cap 30).
Baseline:  152112017-B 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114021-A 152114024-B.
Scores:    objective ects,prefs,compact. Ours (ects 30, prefs 0, days 4, gaps 2.0), baseline (ects 30, prefs 0,
           days 4, gaps 2.0): equal on every key. Required baseline: 30 ECTS, gaps 7.0, ours better on gaps;
           valid.
Notes:     Calculus II fits only in section B (P1 Wed 15-17, P2 Thu 11-13) and only if 152114012 or
           152114023 gives way (hand enumeration). Without the cap the least-ECTS rule dropped 152114012;
           with cap 30 keeping 152114012 (5) and 152114021 (4) reaches exactly 30, so 152114023 (6) goes.
           The retake is always placed; the cap and the clash decide which own-year courses give way.

## T3: 3rd-year, 2024, wants Friday free
Input:     tests_students/T3_profile.json: year 3, curriculum 2024, unavailable Fri 09:00-18:00 (hard).
Selection: 152116012-A 152116022-A 152116023-B 152116024-A 152116026-A 152116027-B. 26 ECTS, 4 days,
           1 idle h. Not placed: 152116028 (both sections in unavailable hours). Validator: VALID.
Baseline:  152116012-A 152116022-A 152116023-A 152116024-A 152116026-A 152116027-A.
Scores:    objective ects,prefs,compact. Ours (ects 26, prefs 0, days 4, gaps 1.0), baseline (ects 26, prefs 0,
           days 4, gaps 2.0): ours better on gaps. Required baseline: 7 courses, 28 ECTS, better on placed
           but INVALID (152116028-A is on Friday, in unavailable hours).
Notes:     152116028 (Computer Networks Lab, 2 ECTS) is offered only on Friday, so a hard Friday-free wish
           costs it and the output says so in not_placed. With the lab: 28 ECTS on 5 days.
           152115037 (Design Processes, semester 5) is in the 3rd-year column but not offered: year 3 means
           semester 6, and the student did not ask for it.

## T4: 4th-year, 2021 curriculum, electives by group
Input:     tests_students/T4_profile.json: year 4, curriculum 2021, electives: Teknik Seçmeli A, B, C and
           Teknik Olmayan Seçmeli, 1 each.
Selection: 152118003-A (A) 152118033-A (B) 152118635-A (C) 152118658-A (non-technical). 23 ECTS,
           2 days (Wed, Thu), 1 idle h. Validator: VALID.
Baseline:  152118003-A 152118033-A 152118635-A 152118658-A.
Scores:    objective ects,prefs,compact. Ours (ects 23, prefs 0, days 2, gaps 1.0), baseline (ects 23, prefs 0,
           days 2, gaps 1.0): equal on every key. Required baseline: 23 ECTS, gaps 4.0, ours better on gaps;
           valid.
Notes:     Semester 8 has no compulsory course, so the elective counts give the whole answer. The traps are
           avoided: 152118513 (B) clashes with both Wednesday options of C; 152118033 (Thu 9-13) and
           152118003 (Thu 14-17) share one day without overlap.

## T5: 2nd-year, 2024, avoids one instructor
Input:     tests_students/T5_profile.json: as T1 plus avoid_instructors [<surname on the 152114012-A card>].
Selection: 151014212-A 152114004-A 152114014-B 152114015-A 152114020-B 152114021-A 152114023-B 152114024-B.
           28 ECTS, 4 days, 5 idle h. Not placed: 152114012 (avoided instructor, both sections).
           Validator: VALID.
Baseline:  151014212-A 152114004-A 152114014-B 152114015-A 152114020-B 152114021-A 152114023-A 152114024-B.
Scores:    objective ects,prefs,compact. Ours (ects 28, prefs 0, days 4, gaps 5.0), baseline (ects 28, prefs 0,
           days 4, gaps 9.0): ours better on gaps. Required baseline: 27 ECTS, ours better on ects; INVALID
           (keeps 152114012-A, the avoided instructor).
Notes:     152114012 lists different instructors on A and B, but both cards rotate between the same two
           (data-rotation-with). Decision: rotation partners count, so the instructor teaches both sections
           and the course cannot be kept; it is reported, not silently swapped to section B.

## T6: master's student (YL column), three graduate courses
Input:     tests_students/T6_profile.json: year "YL", want_courses ["503001501"], extra_courses
           ["503002505", "503002506"].
Selection: 503001501-A 503002505-A 503002506-A. Load 9 (3 class hours each), 2 days, 0 idle h.
           Validator: VALID.
Baseline:  503001501-A 503002505-A 503002506-A.
Scores:    objective ects,prefs,compact. Ours (load 9, prefs 3, days 2, gaps 0.0), baseline (load 9, prefs 3,
           days 2, gaps 0.0): equal on every key. Required baseline: empty (no compulsory YL course), ours
           better on wanted; valid.
Notes:     YL cards have no curriculum data (no ECTS, no T+U), so each course counts its 3 weekly class hours
           toward the cap, in the solver and in the validator alike. 503002505 (Wed 9-12) and 503001501
           (Wed 12-15) touch at 12:00 and are both kept: touching is not a clash. The student lists exactly
           the courses to consider; the profile has no "how many courses" field.

## T7: objective changes (2nd-year, Calculus II retake, wants 152114012)
Input:     tests_students/T7_profile.json = examples/profile_objective_demo.json (gpa 3.2, cap 45) and
           T7_nogpa_profile.json (same, gpa null, cap 30). Four runs with --objective as below.
Selection: Common: 152112017-B 152114004-A 152114014-B 152114020-B 152114021-A 152114024-B.
           a) gpa 3.2, ects,prefs,compact: + 152114023-B 152114015-A 151014212-A; 33 ECTS, wanted 0, 4 d, 5 h.
           b) gpa 3.2, prefs,ects,compact: + 152114012-A 152114015-A 151014212-A; 32 ECTS, wanted 1, 4 d, 5 h.
           c) no gpa, ects,prefs,compact: + 152114012-A 152114015-A; 30 ECTS, wanted 1, 4 d, 2 h.
           d) no gpa, compact,ects,prefs: + 152114023-B 151014212-A; 28 ECTS, wanted 0, 3 d, 5 h.
           Validator: VALID for all four runs.
Baseline:  Common: 152112017-B 152114004-A 152114014-B 152114020-B 152114021-A 152114024-B.
           a) + 152114023-B 152114015-A 151014212-A. b) + 152114012-A 152114015-A 151014212-A.
           c) + 152114012-A 152114015-A. d) + 152114023-B 151014212-A. Same as the selection in every run.
Scores:    Each run with its own objective; ours and baseline equal on every key: a) ects 33, prefs 0,
           days 4, gaps 5.0; b) ects 32, prefs 1, days 4, gaps 5.0; c) ects 30, prefs 1, days 4, gaps 2.0;
           d) ects 28, prefs 0, days 3, gaps 5.0. Required baseline (ects 30, prefs 1, days 4, gaps 7.0,
           valid): ours better on placed in a) and b), on gaps in c), on days in d).
Notes:     The retake forces 152114012 (5 ECTS, wanted) or 152114023 (6 ECTS) out. ECTS first keeps the
           bigger one; preferences first keeps the wanted one and gives up 1 ECTS. With cap 30 the ECTS-first
           run already picks the wanted course (it reaches exactly 30). Compact first frees Monday by
           dropping 152114015 and pays 2 ECTS, the wanted course and 3 idle hours.

## T8: 2nd-year, 2024, retaking Atatürk's Principles II (twin course in the same group)
Input:     tests_students/T8_profile.json: as T1 plus gpa null, retakes ["151012209"].
Selection: 151012209-F 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114023-A 152114024-A.
           8 courses, 29 ECTS, 4 days, 2 idle h. Not placed: 152114021 (load cap). Validator: VALID.
Baseline:  151012209-F 152114004-A 152114012-A 152114014-B 152114015-A 152114020-B 152114023-A 152114024-A.
Scores:    objective ects,prefs,compact. Ours (ects 29, prefs 0, days 4, gaps 2.0), baseline (ects 29, prefs 0,
           days 4, gaps 2.0): equal on every key. Required baseline: 27 ECTS, ours better on ects; valid.
Notes:     151014212 (the special section of Atatürk's Principles II, taken in T1) is in the same curriculum
           group as the retake 151012209, so only one may be taken. The retake is hard and wins; the module
           drops 151014212 and says so in notes ("equivalent to a retake ... not taken twice"). Both are
           2 ECTS, so the total stays 29 as in T1; the retake sits on Tue 17-19 and idle hours drop 5 -> 2.
