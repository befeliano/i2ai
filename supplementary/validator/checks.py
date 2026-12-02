"""Validity checks for one course selection. Pure functions over the reader's meetings.

Checks chosen by member B (M40), 2026-12-02: section exists; no overlap (minute level); P1+P2 together;
one section per course; unavailable hours avoided; unwanted courses/instructors absent; retake placed;
equivalent courses not doubled; load cap (30 ECTS, 45 for a high GPA); exclude codes absent.

Input follows supplementary/contracts/CONTRACT.md v1.0:
  selection: list of page keys "<code>-<section>" built from selection[].code + .section
             ("152112017-A" means every part, P1 and P2, of that section; "*-A" and "*-*" are two courses).
  student:   the profile (section 2): curriculum, unavailable [{day, start, end}], avoid_courses,
             avoid_instructors, retakes; plus "gpa" (NOT in contract v1.0 yet, needed for the load cap).
Each check returns a list of violations: {"check": <name>, "detail": <text>}.
"""
from __future__ import annotations

import re
from collections import defaultdict
from itertools import combinations

try:  # package import (from supplementary/: validator.checks) or flat import (inside validator/)
    from .page_reader import norm
except ImportError:
    from page_reader import norm

# Load cap (M40, 2026-12-02): 30 ECTS; 45 ECTS when gpa >= 3.00; no gpa in the profile -> 30.
# A course with no ECTS on the page (graduate courses, code "*") counts as T + U hours (M40, 2026-12-02).
LOAD_CAP = 30
LOAD_CAP_HIGH = 45
GPA_THRESHOLD = 3.0


def _v(check: str, detail: str) -> dict:
    return {"check": check, "detail": detail}


def _hhmm(m: int) -> str:
    return f"{m // 60:02d}:{m % 60:02d}"


def resolve(selection: list[str], meetings: list[dict]) -> tuple[list[dict], list[dict]]:
    """Selection keys -> chosen meetings. Unknown keys become 'section_exists' violations."""
    by_key = {m["key"]: m for m in meetings}
    chosen, bad = [], []
    for key in selection:
        if key in by_key:
            chosen.append(by_key[key])
            continue
        parts = [m for m in meetings if m["key"].startswith(key + "-P")]
        if parts:
            chosen.extend(parts)
        else:
            bad.append(_v("section_exists", f"{key} is not on the page"))
    # the same meeting listed twice counts once
    seen, uniq = set(), []
    for m in chosen:
        if m["key"] not in seen:
            seen.add(m["key"])
            uniq.append(m)
    return uniq, bad


def no_overlap(chosen: list[dict]) -> list[dict]:
    out = []
    for a, b in combinations(chosen, 2):
        if a["day"] == b["day"] and a["start"] < b["end"] and b["start"] < a["end"]:
            out.append(_v("no_overlap", f"{a['key']} {a['day']} {_hhmm(a['start'])}-{_hhmm(a['end'])} overlaps "
                                        f"{b['key']} {_hhmm(b['start'])}-{_hhmm(b['end'])}"))
    return out


def parts_together(chosen: list[dict], meetings: list[dict]) -> list[dict]:
    out = []
    keys = {m["key"] for m in chosen}
    sections = {(m["course_id"], m["section"]) for m in chosen if m["part"]}
    for cid, sec in sorted(sections):
        needed = sorted(m["key"] for m in meetings
                        if m["course_id"] == cid and m["section"] == sec and m["part"])
        missing = [k for k in needed if k not in keys]
        if missing:
            out.append(_v("parts_together", f"split section needs {', '.join(needed)}; missing {', '.join(missing)}"))
    return out


def one_section_per_course(chosen: list[dict]) -> list[dict]:
    secs = defaultdict(set)
    for m in chosen:
        secs[m["course_id"]].add(m["section"])
    return [_v("one_section_per_course", f"{cid.split('|')[0]} ({cid.split('|')[1]}) has sections {sorted(s)}")
            for cid, s in secs.items() if len(s) > 1]


def _minutes(t: str) -> int:
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def unavailable_avoided(chosen: list[dict], student: dict) -> list[dict]:
    out = []
    for slot in student.get("unavailable", []):
        s, e = _minutes(slot["start"]), _minutes(slot["end"])
        for m in chosen:
            if m["day"] == slot["day"] and m["start"] < e and s < m["end"]:
                when = f"{m['day']} {_hhmm(m['start'])}-{_hhmm(m['end'])}"
                out.append(_v("unavailable_avoided", f"{m['key']} {when} falls in unavailable "
                                                     f"{slot['day']} {slot['start']}-{slot['end']}"))
    return out


def unwanted_absent(chosen: list[dict], student: dict) -> list[dict]:
    out = []
    bad_codes = set(student.get("avoid_courses", []))
    bad_names = [norm(n) for n in student.get("avoid_instructors", []) if norm(n)]
    flagged = set()
    for m in chosen:
        if m["code"] in bad_codes and m["code"] not in flagged:
            flagged.add(m["code"])
            out.append(_v("unwanted_absent", f"unwanted course {m['code']} selected ({m['key']})"))
        # Instructor match: the student's text is a substring of the normalised instructor name.
        # OPEN QUESTION (Q9): rotation partners and "tbd" — for now rotation partners count, tbd never matches.
        teachers = [m["instructor"]] + m["rotation"]
        for name in bad_names:
            if any(name in t for t in teachers if t != "tbd"):
                out.append(_v("unwanted_absent", f"unwanted instructor '{name}' teaches {m['key']}"))
    return out


def exclude_absent(chosen: list[dict], student: dict) -> list[dict]:
    """Codes in the profile's 'exclude' (already passed) must not be selected (M40, 2026-12-02 13:55)."""
    bad = set(student.get("exclude", []))
    hits = sorted({m["code"] for m in chosen if m["code"] in bad})
    return [_v("exclude_absent", f"excluded course {c} is in the selection") for c in hits]


def curriculum_of(student: dict) -> str:
    """Missing or empty curriculum -> "2024" (DECISIONS 2026-12-02 14:03)."""
    return str(student.get("curriculum") or "2024")


def retake_placed(chosen: list[dict], student: dict) -> list[dict]:
    codes = {m["code"] for m in chosen}
    return [_v("retake_placed", f"retake course {c} is not in the selection")
            for c in student.get("retakes", []) if c not in codes]


def no_equivalent_double(chosen: list[dict], student: dict) -> list[dict]:
    """Two different compulsory courses filling the same requirement group (e.g. Turkish II and its special
    section) in the student's curriculum template."""
    tpl = curriculum_of(student)
    groups = defaultdict(set)
    for m in chosen:
        info = m["templates"].get(tpl)
        if info and info.get("type") == "zorunlu" and info.get("group"):
            groups[info["group"]].add(m["code"])
    return [_v("no_equivalent_double", f"requirement group '{g}' filled twice by {sorted(c)}")
            for g, c in groups.items() if len(c) > 1]


def ects_of(course: dict, curriculum: str) -> tuple[int | None, str]:
    """(ECTS, source): the student's template, else the other template, else T + U hours, else None."""
    tpls = course["templates"]
    for t in [str(curriculum)] + [k for k in tpls if k != str(curriculum) and not k.startswith("_")]:
        e = tpls.get(t, {}).get("ects")
        if isinstance(e, int):
            return e, f"template {t}"
    hours = re.fullmatch(r"\s*(\d+)\s*\+\s*(\d+)\s*", tpls.get("_hours", ""))
    if hours:
        return int(hours.group(1)) + int(hours.group(2)), "T+U hours"
    return None, "unknown"


def load_cap(chosen: list[dict], student: dict) -> tuple[list[dict], list[str]]:
    gpa = student.get("gpa")
    cap = LOAD_CAP_HIGH if gpa is not None and gpa >= GPA_THRESHOLD else LOAD_CAP
    total, estimated, unknown, seen = 0, [], [], set()
    for m in chosen:
        if m["course_id"] in seen:
            continue
        seen.add(m["course_id"])
        e, src = ects_of(m, curriculum_of(student))
        if e is None:
            unknown.append(m["key"])
            continue
        total += e
        if src == "T+U hours":
            estimated.append(f"{m['key']}={e}")
    notes = [f"ECTS total {total}, cap {cap} (gpa={gpa})"]
    if gpa is None:
        notes.append("no gpa in the profile: cap 30")
    if estimated:
        notes.append(f"no ECTS on the page, T+U hours used: {', '.join(estimated)}")
    if unknown:
        notes.append(f"no ECTS and no T+U on the page for {', '.join(unknown)}; counted as 0")
    viol = [_v("load_cap", f"ECTS total {total} exceeds cap {cap}")] if total > cap else []
    return viol, notes


def validate(selection: list[str], student: dict, meetings: list[dict]) -> dict:
    chosen, violations = resolve(selection, meetings)
    violations += no_overlap(chosen)
    violations += parts_together(chosen, meetings)
    violations += one_section_per_course(chosen)
    violations += unavailable_avoided(chosen, student)
    violations += unwanted_absent(chosen, student)
    violations += retake_placed(chosen, student)
    violations += exclude_absent(chosen, student)
    violations += no_equivalent_double(chosen, student)
    cap_viol, notes = load_cap(chosen, student)
    violations += cap_viol
    return {"valid": not violations, "violations": violations, "notes": notes,
            "meetings": [m["key"] for m in chosen]}
