# a-solver — member A (M79), Opus 5.5 medium
Writes: supplementary/module/solver*, supplementary/handoffs/a-solver.md. Input: the parser contract only.
Task: given one student's profile, choose courses and one section each, valid and best by the objective.
Already decided by members: no overlapping meetings; one failed lower-year course is always placed; graduate
courses kept but ranked low. Open (ask M79, options in supplementary/analysis/open_questions.md):
Q1 objective, Q2 hard vs soft rules, Q6 equivalent courses, Q7 load cap, Q8 which course gives way when a
retake does not fit (6 such cases exist), Q12 ties, Q15 several retakes, Q16 elective counts.
Design hint to present (not to impose): the objective as a swappable function, so "When the objective
changes" can be shown by running the same student with two objectives.
Done when: a student profile -> selection + explanation runs end to end on the live page (evidence in handoff).
