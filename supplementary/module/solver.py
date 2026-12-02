"""Exact course-selection solver (contract v1.2: timetable + profile -> selection).

Search: depth-first branch and bound over "slots". A slot is one requirement (a retake, a compulsory
course or a set of equivalent compulsory courses, one elective course, one optional course). Each slot
offers its admissible (course, section) options and, unless it is a retake, the option "not taken".
Every complete assignment without a minute-level clash is scored by a lexicographic key; a branch is cut
only when an admissible upper bound of that key is strictly below the best key found, and a clash cuts
only assignments that are invalid anyway. So the result is the true optimum (exact), and with
prune=False the same code enumerates every assignment (used to check exactness on real profiles).
Hard load cap (v1.2): total ECTS <= 30, or 45 if gpa >= 3.00; ECTS null -> other template's ECTS,
T+U, weekly class hours. Ties on the
whole key: fewest meetings after 17:00, then the smallest sorted (code, section) list.
Floor (floor=True): the key starts with (placed requirements, placed wanted courses), so retakes,
compulsory courses, the elective quota and then as many want_courses as fit are placed before the
objective order applies. Only wanted electives and optional (off-term, graduate) courses count there;
a wanted own-year compulsory course stays a soft preference (prefs).
scenarios=N also returns up to N ranked alternative valid selections (no strict subsets of earlier ones).

Python 3.9, standard library only.
"""
import json
import sys
import unicodedata

SCHEMA_VERSION = "1.2"
EVENING = 17 * 60     # tie-break Q12: fewer meetings running after 17:00
DEFAULT_OBJECTIVE = ("ects", "prefs", "compact")
OBJECTIVE_KEYS = ("ects", "prefs", "compact", "days", "gaps")
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
MAX_KEEP = 256        # scenarios: at most this many ranked leaves are scanned for non-subset alternatives
GRAD_YEARS = ("YL", "Dk")


# ---------------------------------------------------------------- text and time helpers
def fold(text):
    """Turkish-aware, case- and accent-insensitive form used for every substring match."""
    s = unicodedata.normalize("NFC", str(text or ""))
    s = s.replace("I", "ı").replace("İ", "i").lower()
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return s.replace("ı", "i").strip()


def to_min(value):
    if isinstance(value, (int, float)):
        return int(value)
    h, m = str(value).strip().split(":")
    return int(h) * 60 + int(m)


def hhmm(minutes):
    return "%02d:%02d" % (minutes // 60, minutes % 60)


def meet_txt(m):
    return "%s %s-%s" % (m["day"], hhmm(m["start"]), hhmm(m["end"]))


def overlaps(a, b):
    return a["day"] == b["day"] and a["start"] < b["end"] and b["start"] < a["end"]


# ---------------------------------------------------------------- options and slots
class Option(object):
    """One course with one section: all its meetings (P1 + P2) are taken together."""

    def __init__(self, course, section, ects, prefs, low, load=None):
        self.course = course
        self.code = course["code"]
        self.cid = course["id"]
        self.section = section["section"]
        self.meetings = [{"day": m["day"], "start": int(m["start"]), "end": int(m["end"]),
                          "key": m.get("key", "")} for m in section.get("meetings", [])]
        self.ects = ects                              # value in the objective
        self.load = ects if load is None else load    # ECTS counted against the load cap
        self.prefs = prefs
        self.low = low
        self.wanted = 0       # 1 if the course is in want_courses (counted in the floor)
        self.tb = (self.code, self.section)


class Slot(object):
    def __init__(self, kind, label, options, group=None, rejected=None):
        self.kind = kind          # retake | compulsory | elective | optional
        self.label = label        # code(s) shown in not_placed
        self.options = options
        self.rejected = list(rejected or [])    # sections refused before the search, with the cause
        self.group = group        # elective group name (cap applies) or None
        self.max_ects = max([o.ects for o in options] or [0])
        self.max_prefs = max([o.prefs for o in options] or [0])
        if kind not in ("elective", "optional"):    # wanted retake / own-year compulsory: soft only (M40)
            for o in options:
                o.wanted = 0
        self.max_wanted = max([o.wanted for o in options] or [0])
        self.counts = kind in ("retake", "compulsory", "elective")
        self.forced = kind == "retake"    # no "not taken" branch


def _profile_codes(values):
    return [str(v).strip() for v in (values or []) if str(v).strip()]


def _find(courses, code):
    """Courses matching a profile code: by id first, then by code (code '*' may have several ids)."""
    hit = [c for c in courses if c["id"] == code]
    return hit or [c for c in courses if c["code"] == code]


def _instructors(section):
    if section.get("instructor_tbd"):
        return []
    return list(section.get("instructors") or []) + list(section.get("rotation_with") or [])


def _matches_any(text_list, needles):
    hay = [fold(t) for t in text_list]
    return any(n and n in h for n in needles for h in hay)


def _is_grad(course):
    return str(course.get("year")) in GRAD_YEARS


# ---------------------------------------------------------------- model building
def build_model(timetable, profile):
    courses = timetable.get("courses", [])
    year = str(profile.get("year"))
    cur = str(profile.get("curriculum") or "2024")     # missing or null -> 2024 (M79)
    undergrad = year not in GRAD_YEARS
    exclude = set(_profile_codes(profile.get("exclude")))
    retakes = _profile_codes(profile.get("retakes"))
    want = set(_profile_codes(profile.get("want_courses")))
    extra = set(_profile_codes(profile.get("extra_courses")))
    avoid_c = [fold(x) for x in profile.get("avoid_courses") or [] if fold(x)]
    avoid_i = [fold(x) for x in profile.get("avoid_instructors") or [] if fold(x)]
    want_i = [fold(x) for x in profile.get("want_instructors") or [] if fold(x)]
    unavail = []
    for u in profile.get("unavailable") or []:
        unavail.append({"day": u["day"], "start": to_min(u.get("start", "00:00")),
                        "end": to_min(u.get("end", "24:00"))})
    notes, errors, not_placed = [], [], []
    ects_noted = set()
    gpa = profile.get("gpa")
    cap = 30
    if gpa is not None:
        if isinstance(gpa, bool) or not isinstance(gpa, (int, float)) or not 0.0 <= gpa <= 4.0:
            errors.append("gpa %r is not a number in 0.00-4.00" % (gpa,))
        elif gpa >= 3.0:
            cap = 45

    def note_once(course, text):
        if course["id"] not in ects_noted:
            ects_noted.add(course["id"])
            notes.append(text)

    def load_of(course, section):
        """ECTS counted against the cap (Q2: own ECTS, other template ECTS, T+U, weekly class hours)."""
        tpls = course.get("curricula") or {}
        tpl = tpls.get(cur)
        if tpl and tpl.get("ects") is not None:
            return tpl["ects"]
        others = [(k, tpls[k]) for k in sorted(tpls) if k != cur]
        for k, src in others:     # order (M79 = validator): own ECTS, other ECTS, T+U, class hours
            if src.get("ects") is not None:
                note_once(course, "%s: no ECTS in curriculum %s, counted as curriculum %s ECTS = %s"
                          % (course["code"], cur, k, src["ects"]))
                return src["ects"]
        for src in ([tpl] if tpl else []) + [t for _, t in others]:
            if src.get("theory") is not None or src.get("practice") is not None:
                tu = int(src.get("theory") or 0) + int(src.get("practice") or 0)
                note_once(course, "%s: no ECTS in curriculum %s, counted as T+U = %d" % (course["code"], cur, tu))
                return tu
        hours = sum(int(m["end"]) - int(m["start"]) for m in section.get("meetings", [])) // 60
        note_once(course, "%s: no ECTS and no T+U on the page, counted as %d weekly class hours"
                  % (course["code"], hours))
        return hours

    def ects_of(course, section):
        """ECTS in the objective: graduate courses for an undergraduate count 0 (decision Q4)."""
        load = load_of(course, section)
        return 0 if (undergrad and _is_grad(course)) else load

    def course_avoided(course):
        return bool(avoid_c) and _matches_any([course["code"], course["id"], course.get("name", "")], avoid_c)

    def options_for(course, prefs_base, low, reasons):
        """Admissible sections of a course; rejected ones are explained in `reasons`."""
        opts = []
        for sec in course.get("sections", []):
            tag = "%s-%s" % (course["code"], sec["section"])
            if avoid_i and _matches_any(_instructors(sec), avoid_i):
                reasons.append("%s: avoided instructor" % tag)
                continue
            bad = [m for m in sec.get("meetings", []) for u in unavail if overlaps(
                {"day": m["day"], "start": int(m["start"]), "end": int(m["end"])}, u)]
            if bad:
                reasons.append("%s: %s is in unavailable hours" % (tag, meet_txt(bad[0])))
                continue
            if not sec.get("meetings"):
                reasons.append("%s: no meetings on the page" % tag)
                continue
            p = prefs_base + (1 if want_i and _matches_any(_instructors(sec), want_i) else 0)
            o = Option(course, sec, ects_of(course, sec), p, low, load_of(course, sec))
            o.wanted = 1 if (course["code"] in want or course["id"] in want) else 0
            opts.append(o)
        return opts

    def pref_base(course):
        return (1 if course["code"] in want or course["id"] in want else 0) + \
               (1 if course["code"] in extra or course["id"] in extra else 0)

    used = set()          # course ids already in a slot or rejected
    slots = []

    def gkey(c):
        tpl = (c.get("curricula") or {}).get(cur)
        return fold(tpl.get("group")) if tpl and tpl.get("group") else None
    retake_groups = set()

    # 1. retakes: hard
    for code in retakes:
        found = [c for c in _find(courses, code) if c["id"] not in used]
        if not found:
            errors.append("retake %s is not offered on the page" % code)
            continue
        reasons, opts = [], []
        for c in found:
            used.add(c["id"])
            if gkey(c):
                retake_groups.add(gkey(c))
            if course_avoided(c):
                reasons.append("%s: in avoid_courses" % c["code"])
                continue
            opts.extend(options_for(c, pref_base(c), 0, reasons))
        if not opts:
            errors.append("retake %s has no admissible section (%s)" % (code, "; ".join(reasons)))
            continue
        slots.append(Slot("retake", code, opts, rejected=reasons))

    # 2. own-year compulsory courses; same curriculum group = equivalent, one slot
    # Term from the data (the fall page has no semester meta tag): if most compulsory courses of the
    # student's template sit in odd semesters, the page is a fall term and year y means semester 2y-1.
    sems = []
    for c in courses:
        t = (c.get("curricula") or {}).get(cur) or {}
        if t.get("type") == "compulsory" and str(t.get("semester") or "").isdigit():
            sems.append(int(t["semester"]))
    fall_term = sum(1 for s in sems if s % 2) > len(sems) / 2.0
    groups = {}
    order = []
    for c in courses:
        tpl = (c.get("curricula") or {}).get(cur)
        if not tpl or tpl.get("type") != "compulsory":
            continue
        if undergrad:     # own year = spring semester of that year in the student's template (M79, Q2)
            if str(tpl.get("semester")) != str(2 * int(year) - (1 if fall_term else 0)):
                continue
        elif str(c.get("year")) != year:      # YL / Dk: no semester numbering, use the page column
            continue
        if c["id"] in used or c["code"] in exclude or c["id"] in exclude:
            continue
        key = fold(tpl.get("group")) or c["id"]
        if key in retake_groups:      # a retake covers its curriculum group (equivalent courses)
            used.add(c["id"])
            notes.append("%s: equivalent to a retake (same group in curriculum %s), not taken twice"
                         % (c["code"], cur))
            continue
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(c)
    for c in courses:     # wanted courses equivalent to an own-year compulsory course join its slot
        k = gkey(c)
        if k in groups and c not in groups[k] and c["id"] not in used and \
                (c["code"] in want | extra or c["id"] in want | extra):
            groups[k].append(c)
    for key in order:
        members = groups[key]
        reasons, opts = [], []
        for c in members:
            used.add(c["id"])
            if course_avoided(c):
                reasons.append("%s: in avoid_courses" % c["code"])
                continue
            opts.extend(options_for(c, pref_base(c), 0, reasons))
        label = "/".join(sorted(c["code"] for c in members))
        if len(members) > 1:
            notes.append("equivalent courses (same group in curriculum %s), at most one taken: %s"
                         % (cur, label))
        if not opts:
            not_placed.append({"code": label, "reason": "; ".join(reasons) or "no section"})
            continue
        slots.append(Slot("compulsory", label, opts, rejected=reasons))

    # 3. electives: exactly N per group (fewer only if impossible)
    caps = {}
    elective_rejected = {}    # group -> courses with no admissible section, with the cause
    members_map = timetable.get("elective_group_members") or {}
    for gname, n in (profile.get("electives") or {}).items():
        n = int(n or 0)
        if n <= 0:
            continue
        g = fold(gname)
        caps[gname] = n
        codes = set()
        for k, v in members_map.items():
            if fold(k) == g:
                codes.update(str(x) for x in v)
        cands = [c for c in courses if c["code"] in codes or c["id"] in codes
                 or any(fold(x) == g for x in c.get("elective_groups") or [])]
        if not any(fold(k) == g for k in members_map) and not cands:
            notes.append("elective group '%s' not found on the page" % gname)
        cands.sort(key=lambda c: c["id"])
        for c in cands:
            if c["id"] in used or c["code"] in exclude or c["id"] in exclude:
                continue
            if undergrad and _is_grad(c) and not (c["code"] in want | extra or c["id"] in want | extra):
                continue
            if course_avoided(c):
                continue
            used.add(c["id"])
            reasons = []
            opts = options_for(c, pref_base(c), 0, reasons)
            if opts:
                slots.append(Slot("elective", c["code"], opts, group=gname, rejected=reasons))
            else:
                elective_rejected.setdefault(gname, []).append("%s: %s" % (c["code"], "; ".join(reasons)))

    # 4. optional courses asked for by the student (soft); graduate ones ranked low
    for code in sorted(want | extra):
        found = [c for c in _find(courses, code) if c["id"] not in used]
        if not found and not any(c["id"] in used for c in _find(courses, code)):
            not_placed.append({"code": code, "reason": "not offered on the page"})
        for c in found:
            used.add(c["id"])
            if c["code"] in exclude or c["id"] in exclude:
                continue
            if course_avoided(c):
                not_placed.append({"code": c["code"], "reason": "wanted but also in avoid_courses"})
                continue
            low = 1 if (undergrad and _is_grad(c)) else 0
            reasons = []
            opts = options_for(c, 0 if low else pref_base(c), low, reasons)
            if not opts:
                not_placed.append({"code": c["code"], "reason": "; ".join(reasons) or "no section"})
                continue
            slots.append(Slot("optional", c["code"], opts, rejected=reasons))

    return {"slots": slots, "caps": caps, "notes": notes, "errors": errors, "not_placed": not_placed,
            "cap": cap, "elective_rejected": elective_rejected}


# ---------------------------------------------------------------- scoring
def day_gaps(meetings):
    """Distinct campus days and idle minutes between classes on the same day."""
    by_day = {}
    for m in meetings:
        by_day.setdefault(m["day"], []).append((m["start"], m["end"]))
    gaps = 0
    for ivs in by_day.values():
        ivs.sort()
        end = ivs[0][1]
        for s, e in ivs[1:]:
            if s > end:
                gaps += s - end
            end = max(end, e)
    return len(by_day), gaps


def _key(objective, count, ects, prefs, days, gaps, low, floor, wanted=0):
    k = [count, wanted] if floor else []
    for o in objective:
        if o == "ects":
            k.append(ects)
        elif o == "prefs":
            k.append(prefs)
        elif o == "compact":
            k.extend([-days, -gaps])
        elif o == "days":
            k.append(-days)
        elif o == "gaps":
            k.append(-gaps)
    k.append(low)
    return tuple(k)


def _rank(entry):
    """Sort order of kept leaves: larger key first, then the tie-break (fewer late meetings, codes)."""
    return (tuple(-x for x in entry[0]), entry[1])


# ---------------------------------------------------------------- search
def search(slots, caps, objective, floor=True, prune=True, cap=None, keep=1, accept=None, min_floor=None):
    """Exact depth-first branch and bound. Returns (best options list, key, stats).

    keep > 1: the `keep` best complete assignments are kept (stats["top"], best first, as
    (key, tie-break, options)); a branch is cut only when its bound is below the keep-th best key,
    so the list is exact. accept(options) -> bool filters leaves; min_floor (a key prefix) cuts
    every branch whose floor part cannot reach it.
    """
    n = len(slots)
    top = []          # kept leaves, sorted by _rank (best first)
    stats = {"nodes": 0, "leaves": 0, "pruned": 0}
    picked = []
    meetings = []
    used_cap = dict((g, 0) for g in caps)
    tot = {"count": 0, "ects": 0, "prefs": 0, "low": 0, "load": 0, "wanted": 0}
    nfl = len(min_floor) if min_floor else 0

    def bound(i):
        """Admissible upper bound of the key over all completions from slot i on."""
        cnt, ects, prefs, low, wanted = tot["count"], tot["ects"], tot["prefs"], tot["low"], tot["wanted"]
        left = dict((g, caps[g] - used_cap[g]) for g in caps)
        per_group = {}
        for s in slots[i:]:
            if s.group is not None:
                per_group.setdefault(s.group, []).append(s)
                continue
            cnt += 1 if s.counts else 0
            ects += s.max_ects
            prefs += s.max_prefs
            wanted += s.max_wanted
            low += max(o.low for o in s.options)
        for g, lst in per_group.items():
            k = max(left[g], 0)
            cnt += min(k, len(lst))
            ects += sum(sorted((s.max_ects for s in lst), reverse=True)[:k])
            prefs += sum(sorted((s.max_prefs for s in lst), reverse=True)[:k])
            wanted += sum(sorted((s.max_wanted for s in lst), reverse=True)[:k])
        if cap is not None:     # objective ECTS <= load <= cap for every option
            ects = min(ects, cap)
        days, _ = day_gaps(meetings) if meetings else (0, 0)
        return _key(objective, cnt, ects, prefs, days, 0, low, floor, wanted)

    def leaf():
        stats["leaves"] += 1
        if accept is not None and not accept(picked):
            return
        days, gaps = day_gaps(meetings) if meetings else (0, 0)
        key = _key(objective, tot["count"], tot["ects"], tot["prefs"], days, gaps, tot["low"], floor,
                   tot["wanted"])
        if nfl and key[:nfl] < tuple(min_floor):
            return
        late = sum(1 for o in picked for m in o.meetings if m["end"] > EVENING)
        entry = (key, (late, tuple(sorted(o.tb for o in picked))), list(picked))
        if len(top) < keep or _rank(entry) < _rank(top[-1]):
            top.append(entry)
            top.sort(key=_rank)
            del top[keep:]

    def rec(i):
        stats["nodes"] += 1
        if i == n:
            leaf()
            return
        if prune and (len(top) >= keep or nfl):
            b = bound(i)
            if (len(top) >= keep and b < top[-1][0]) or (nfl and b[:nfl] < tuple(min_floor)):
                stats["pruned"] += 1
                return
        s = slots[i]
        capped = s.group is not None and used_cap[s.group] >= caps[s.group]
        if not capped:
            for o in s.options:
                if cap is not None and tot["load"] + o.load > cap:
                    continue
                if any(overlaps(a, b) for a in o.meetings for b in meetings):
                    continue
                picked.append(o)
                meetings.extend(o.meetings)
                if s.group is not None:
                    used_cap[s.group] += 1
                tot["count"] += 1 if s.counts else 0
                tot["ects"] += o.ects
                tot["load"] += o.load
                tot["prefs"] += o.prefs
                tot["low"] += o.low
                tot["wanted"] += o.wanted
                rec(i + 1)
                tot["count"] -= 1 if s.counts else 0
                tot["ects"] -= o.ects
                tot["load"] -= o.load
                tot["prefs"] -= o.prefs
                tot["low"] -= o.low
                tot["wanted"] -= o.wanted
                if s.group is not None:
                    used_cap[s.group] -= 1
                del meetings[len(meetings) - len(o.meetings):]
                picked.pop()
        if s.forced and s.kind != "retake":     # alternatives(): slot restricted to the best's courses
            return
        if s.kind != "retake":
            rec(i + 1)

    rec(0)
    stats["top"] = top
    if not top:
        return None, None, stats
    return top[0][2], top[0][0], stats


def alternatives(slots, caps, objective, best, best_key, count, floor=True, prune=True, cap=None):
    """Up to `count` other valid selections after `best` (scenario 1), exact, best key first.

    Each one keeps every hard rule, the load cap and the floor of the best (same number of required and
    wanted courses). Step 1 (M79): scenario k >= 2 is the best-ranked selection whose set of ELECTIVE
    courses (options of slots with a group) differs from the elective set of every earlier scenario and
    is not a subset of one (so "drop the elective, keep another course" does not count), so the student
    sees other electives, not only other sections. Step 2, when step 1 finds nothing more
    (no electives asked, or no other elective fits): the old ranking fills the rest, first the same
    courses in other sections, then other course sets; a strict subset of an earlier scenario is hidden.
    Fewer than `count` may come back."""
    if count <= 0 or best is None:
        return []
    elective = set(id(o) for s in slots if s.group is not None for o in s.options)

    def elective_set(pick):
        return frozenset(o.cid for o in pick if id(o) in elective)

    min_floor = best_key[:2] if floor else None
    out = []
    seen = [elective_set(best)]
    if elective:
        while len(out) < count:    # step 1: a new elective set each time (exact: one search per scenario)
            _, _, st = search(slots, caps, objective, floor=floor, prune=prune, cap=cap, keep=1,
                              accept=lambda p: not any(elective_set(p) <= x for x in seen),
                              min_floor=min_floor)
            if not st["top"]:
                break
            out.append(st["top"][0])
            seen.append(elective_set(st["top"][0][2]))
    if len(out) < count:
        out.extend(_ranked_alternatives(slots, caps, objective, best, [e[2] for e in out], count - len(out),
                                        min_floor, floor, prune, cap))
    return out


def _ranked_alternatives(slots, caps, objective, best, earlier_picks, count, min_floor, floor, prune, cap):
    """Step 2 of alternatives(): same courses as `best` in other sections (best key first), then other
    course sets (best key first). Skips any selection already shown (`best`, `earlier_picks`) and any
    strict subset of a shown one."""
    shown = [best] + list(earlier_picks)
    shown_tb = [sorted(o.tb for o in p) for p in shown]
    cids = set(o.cid for o in best)
    same = []
    for s in slots:       # same course set: only those courses, each one must be taken
        opts = [o for o in s.options if o.cid in cids]
        if opts:
            r = Slot(s.kind, s.label, opts, group=s.group)
            r.forced = True
            same.append(r)
    _, _, st = search(same, caps, objective, floor=floor, prune=prune, cap=cap, keep=count + len(shown),
                      min_floor=min_floor)
    out = [e for e in st["top"] if sorted(o.tb for o in e[2]) not in shown_tb][:count]
    need = count - len(out)
    keep = need + len(shown)
    while need > 0:       # other course sets; a strict subset of an earlier scenario is hidden (M40)
        _, _, st = search(slots, caps, objective, floor=floor, prune=prune, cap=cap, keep=keep,
                          accept=lambda p: set(o.cid for o in p) != cids, min_floor=min_floor)
        earlier = [set(o.tb for o in p) for p in shown] + [set(o.tb for o in e[2]) for e in out]
        extra = []
        for e in st["top"]:
            tbs = set(o.tb for o in e[2])
            if not any(tbs <= x for x in earlier):    # already shown, or a strict subset of one
                extra.append(e)
                earlier.append(tbs)
        if len(extra) >= need or len(st["top"]) < keep or keep >= MAX_KEEP:
            out.extend(extra[:need])
            break
        keep *= 4         # too many hidden subsets: look further down the ranking
    return out


# ---------------------------------------------------------------- explanation
def _why_not(slot, chosen, cap=None):
    """Why a slot was left out: every real cause for every section (drill A3).

    Sections refused before the search (unavailable hours, avoided instructor, no meetings) keep the
    cause found in options_for; each admissible section lists its clashes and the load cap, all that apply.
    """
    taken = [(o, m) for o in chosen for m in o.meetings]
    load = sum(o.load for o in chosen)
    parts = list(slot.rejected)
    for opt in slot.options:
        hits = []
        for m in opt.meetings:
            for o, tm in taken:
                if overlaps(m, tm):
                    role = "retake " if o.kind == "retake" else ""
                    hits.append("%s%s-%s (%s)" % (role, o.code, o.section, meet_txt(tm)))
        tag = "%s-%s" % (opt.code, opt.section)
        causes = []
        if hits:
            causes.append("clashes with %s" % ", ".join(sorted(set(hits))))
        if cap is not None and load + opt.load > cap:
            causes.append("load cap %d ECTS (selection %d + %d > %d)" % (cap, load, opt.load, cap))
        parts.append("%s: %s" % (tag, " and ".join(causes)) if causes else "%s fits but lowers the objective" % tag)
    return "; ".join(parts)


def _describe(pick, slots, caps, model, cap):
    """selection, not_placed (search part only) and score of one complete assignment."""
    not_placed = []
    chosen_ids = set(id(o) for o in pick)
    for s in slots:
        if any(id(o) in chosen_ids for o in s.options) or s.kind == "elective":
            continue
        not_placed.append({"code": s.label, "reason": _why_not(s, pick, cap)})
    for g, n in sorted(caps.items()):
        got = sum(1 for o in pick for s in slots if s.group == g and o in s.options)
        if got < n:
            lst = [s for s in slots if s.group == g and not any(o in s.options for o in pick)]
            why = "; ".join(["%s: %s" % (s.label, _why_not(s, pick, cap)) for s in lst]
                            + model["elective_rejected"].get(g, [])) or "no admissible course"
            not_placed.append({"code": g, "reason": "elective group: %d of %d placed (%s)" % (got, n, why)})
    pick = sorted(pick, key=lambda o: o.tb)
    selection = [{"code": o.code, "section": o.section, "name": o.course.get("name", ""),
                  "ects": o.load, "kind": o.kind,
                  "meetings": [{"day": m["day"], "start": m["start"], "end": m["end"]} for m in o.meetings]}
                 for o in pick]
    allm = [m for o in pick for m in o.meetings]
    days, gaps = day_gaps(allm) if allm else (0, 0)
    score = {"courses": len(pick),     # all chosen courses
             "placed": sum(1 for o in pick if o.kind != "optional"),   # required ones only (floor)
             "ects": sum(o.ects for o in pick), "load": sum(o.load for o in pick),
             "load_cap": cap, "prefs": sum(o.prefs for o in pick),
             "days": days, "gaps": round(gaps / 60.0, 2)}
    return selection, not_placed, score


def solve(timetable, profile, objective=DEFAULT_OBJECTIVE, floor=True, prune=True, scenarios=1):
    """Best selection for one student (contract v1.0 section 3).

    objective: lexicographic order of "ects", "prefs", "compact" (= days then gaps), "days", "gaps".
    floor: if True, the number of placed requirements (retakes, compulsory slots, elective quota) and
    then the number of placed wanted courses (want_courses that are electives or optional courses, not
    own-year compulsory ones) are maximised before the objective, so an
    order like ["compact", ...] cannot answer "take nothing".
    scenarios: N > 1 adds result["scenarios"], up to N selections best first (scenario 1 = the main
    result; then the best selections with a different set of elective courses each, then, if none is
    left, the same courses in other sections and other course sets; all with the same floor).
    Each item: {"selection", "not_placed", "score"}. N = 1 (default) leaves the output unchanged.
    """
    objective = [str(o).strip().lower() for o in objective]
    for o in objective:
        if o not in OBJECTIVE_KEYS:
            raise ValueError("unknown objective key %r (allowed: %s)" % (o, ", ".join(OBJECTIVE_KEYS)))
    model = build_model(timetable, profile)
    slots, caps = model["slots"], model["caps"]
    out = {"schema_version": SCHEMA_VERSION, "objective": objective, "selection": [],
           "not_placed": list(model["not_placed"]), "score": {}, "feasible": False,
           "notes": list(model["notes"]) + ["page: %s" % w for w in timetable.get("warnings") or []]}
    if scenarios > 1:
        out["scenarios"] = []
    if model["errors"]:
        out["reason"] = "; ".join(model["errors"])
        return out
    cap = model["cap"]
    out["load_cap"] = cap
    pick, key, stats = search(slots, caps, objective, floor=floor, prune=prune, cap=cap)
    if pick is None:
        need = sum(min(o.load for o in s.options) for s in slots if s.kind == "retake")
        if need > cap:
            out["reason"] = "the retakes need %d ECTS, above the load cap %d ECTS" % (need, cap)
        else:
            out["reason"] = "the retakes clash with each other in every section combination"
        return out
    for s in slots:
        for o in s.options:
            o.kind = s.kind
    selection, not_placed, score = _describe(pick, slots, caps, model, cap)
    out["selection"] = selection
    out["not_placed"].extend(not_placed)
    out["score"] = score
    out["feasible"] = True
    out["search"] = {"exact": True, "pruning": prune, "slots": len(slots), "nodes": stats["nodes"],
                     "complete_assignments": stats["leaves"], "pruned": stats["pruned"]}
    if scenarios > 1:
        out["scenarios"].append({"selection": selection, "not_placed": list(out["not_placed"]), "score": score})
        for _, _, alt in alternatives(slots, caps, objective, pick, key, scenarios - 1,
                                      floor=floor, prune=prune, cap=cap):
            sel, np_, sc = _describe(alt, slots, caps, model, cap)
            out["scenarios"].append({"selection": sel, "not_placed": list(model["not_placed"]) + np_,
                                     "score": sc})
    return out


def main(argv):
    if len(argv) < 2:
        print("usage: python -m module.solver TIMETABLE.json PROFILE.json [ects,prefs,compact] [--no-prune]")
        return 2
    with open(argv[0], encoding="utf-8") as f:
        tt = json.load(f)
    with open(argv[1], encoding="utf-8") as f:
        prof = json.load(f)
    args = [a for a in argv[2:] if not a.startswith("--")]
    obj = args[0].split(",") if args else DEFAULT_OBJECTIVE
    res = solve(tt, prof, obj, floor="--no-floor" not in argv, prune="--no-prune" not in argv)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
