"""Baseline for the "Checks" comparison: our selection vs a simple selection that ignores the student's wishes.

Baseline (assignment part 2): the same course codes as our selection, sorted by code; sections tried in page
order (A, B, ...) depth-first; the FIRST combination without a time clash between its sections is returned.
It ignores every wish: unavailable hours, avoid / want instructors, want courses and the objective.

Strong baseline (M79, part 2): baseline_required() builds its own course set from the student's
REQUIREMENTS only (retakes, own-year compulsory courses with one course per curriculum group, the elective
quota), with no wish at all, then takes the courses in code order, sections in page order, the first section
that has no clash and keeps the load cap; a course that cannot be placed is dropped and listed.

All selections are then scored with OUR objective (the solver's lexicographic key: floor = placed
requirements and placed wanted courses, then the objective order, e.g. ects, prefs, compact = days, gaps).
prefs are counted with the student's wishes, because the scoring is ours. The baseline is also judged by the
independent validator (validator/validate.py, run as a black box on the same page copy), because it may break
the student's hard wishes (busy hours, avoided instructors).

    python -m module.baseline --profile tests_students/T2_profile.json [--objective ects,prefs,compact]
    python -m module.baseline --all tests_students [--json] [--url URL]

The page is fetched once per run (module.parser.fetch); the validator gets that copy with --html, so there is
no other network access. Python 3.9, standard library only (plus the parser's own imports).
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile
import time

from . import parser as page_parser
from .solver import (DEFAULT_OBJECTIVE, build_model, day_gaps, meet_txt, overlaps, solve, _key)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # supplementary/
VALIDATOR = os.path.join(ROOT, "validator", "validate.py")
DEFAULT_URL = "https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html"
CHILD_ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


# ---------------------------------------------------------------- baseline
def _course_for(timetable, code, section):
    """The page course with this code that has this section (code "*" can name two courses)."""
    hits = [c for c in timetable.get("courses", []) if c["code"] == code or c["id"] == code]
    for c in hits:
        if any(s["section"] == section for s in c.get("sections", [])):
            return c
    return hits[0] if hits else None


def baseline(timetable, profile, selection):
    """First clash-free combination of sections for the courses of `selection` (wishes ignored).

    selection: our result's "selection" list (only "code" and "section" are read, to know the courses).
    Returns {"feasible": True, "selection": [{"code", "section", "name", "meetings"}, ...]} or
    {"feasible": False, "reason": ...}. `profile` is not used (the baseline ignores the student's wishes);
    it is kept in the signature so both selections are built from the same inputs.
    """
    courses = []
    for item in selection:
        c = _course_for(timetable, item["code"], item["section"])
        if c is None:
            return {"feasible": False, "reason": "course %s is not on the page" % item["code"]}
        if c not in courses:
            courses.append(c)
    courses.sort(key=lambda c: (c["code"], c["id"]))
    chosen, taken = [], []

    def rec(i):
        if i == len(courses):
            return True
        for sec in courses[i].get("sections", []):          # page order: A, B, ...
            ms = [{"day": m["day"], "start": int(m["start"]), "end": int(m["end"])} for m in sec.get("meetings", [])]
            if any(overlaps(a, b) for a in ms for b in taken):
                continue
            chosen.append((courses[i], sec))
            taken.extend(ms)
            if rec(i + 1):
                return True
            del taken[len(taken) - len(ms):]
            chosen.pop()
        return False

    if not rec(0):
        return {"feasible": False, "reason": "no clash-free combination of sections for these %d courses"
                % len(courses)}
    return {"feasible": True,
            "selection": [{"code": c["code"], "id": c["id"], "section": s["section"], "name": c.get("name", ""),
                           "meetings": [{"day": m["day"], "start": int(m["start"]), "end": int(m["end"])}
                                        for m in s.get("meetings", [])]}
                          for c, s in chosen]}


def baseline_required(timetable, profile):
    """Strong baseline: the student's requirements without any wish, first clash-free sections, load cap kept.

    Course set (the solver's own model, so the same term logic): every retake, every own-year compulsory
    slot (one course per curriculum group) and, per elective group, the quota N given in the profile (the
    count is a requirement, not a wish). want_courses, extra_courses, want_instructors, unavailable hours and
    avoided courses / instructors are ignored. All candidate courses are taken in code order; for each one
    the sections are tried in page order and the first section without a clash and within the load cap is
    taken. A course is skipped when its group is already filled (compulsory group or elective quota); it is
    dropped, with the reason, when no section fits. This is the first-found ("greedy") choice: a depth-first
    search that tries "take" before "skip" reaches exactly this leaf first.
    Returns {"feasible": True, "selection": [...], "dropped": [{"code", "reason"}], "short": [...]}.
    """
    bare = {k: profile.get(k) for k in ("year", "curriculum", "gpa", "retakes", "exclude", "electives")}
    model = build_model(timetable, bare)
    if model["errors"]:
        return {"feasible": False, "reason": "; ".join(model["errors"])}
    cap = model["cap"]
    items = []        # (code, id, slot index, the course's options in page order)
    for i, s in enumerate(model["slots"]):
        if s.kind == "optional":          # only want/extra courses make optional slots; none here
            continue
        by_course = {}
        for o in s.options:
            by_course.setdefault(o.cid, []).append(o)
        for cid, opts in by_course.items():
            items.append((opts[0].code, cid, i, opts))
    items.sort(key=lambda t: (t[0], t[1]))
    filled = {}       # slot index -> True once one of its courses is taken
    quota = dict((g, 0) for g in model["caps"])
    chosen, taken, load, dropped = [], [], 0, []
    for code, cid, i, opts in items:
        s = model["slots"][i]
        if filled.get(i) or (s.group is not None and quota[s.group] >= model["caps"][s.group]):
            continue
        why = []
        for o in opts:
            if load + o.load > cap:
                why.append("%s-%s: load cap %d ECTS (%d + %d)" % (code, o.section, cap, load, o.load))
                continue
            hit = [b for a in o.meetings for b in taken if overlaps(a, b)]
            if hit:
                why.append("%s-%s: clash (%s)" % (code, o.section, ", ".join(sorted(set(meet_txt(b) for b in hit)))))
                continue
            chosen.append(o)
            taken.extend(o.meetings)
            load += o.load
            filled[i] = True
            if s.group is not None:
                quota[s.group] += 1
            break
        else:
            dropped.append({"code": code, "reason": "; ".join(why) or "no section with meetings"})
    short = ["%s: %d of %d" % (g, quota[g], n) for g, n in sorted(model["caps"].items()) if quota[g] < n]
    unfilled = [model["slots"][i].label for i, s in enumerate(model["slots"])
                if s.group is None and s.kind != "optional" and not filled.get(i)]
    return {"feasible": True, "cap": cap, "dropped": dropped, "short": short, "unfilled": unfilled,
            "selection": [{"code": o.code, "id": o.cid, "section": o.section, "name": o.course.get("name", ""),
                           "meetings": [{"day": m["day"], "start": m["start"], "end": m["end"]}
                                        for m in o.meetings]} for o in chosen]}


# ---------------------------------------------------------------- scoring with our objective
def key_names(objective, floor=True):
    """Names of the positions of the solver's key (_key), in order."""
    names = ["placed", "wanted"] if floor else []
    for o in objective:
        names.extend(["days", "gaps"] if o == "compact" else [o])
    return names + ["low"]


def score(timetable, profile, selection, objective=DEFAULT_OBJECTIVE, floor=True):
    """Score any selection with our objective: the solver's "score" dict plus "key" (the lexicographic key).

    The solver's model is built for the profile with its hard wishes removed (unavailable hours, avoided
    courses and instructors), so every section of the page has an option with the solver's ECTS, load and
    prefs values; want_courses / want_instructors stay, because prefs belong to our objective.
    Courses are matched by page id and section: an item's "id" if given, else the page course with that code
    that has that section (code "*" names two courses, "*@1" and "*@3"; known limit: if both had a section
    with the same letter, an item without "id" would match the first one).
    """
    objective = [str(o).strip().lower() for o in objective]
    relaxed = dict(profile, unavailable=[], avoid_courses=[], avoid_instructors=[])
    model = build_model(timetable, relaxed)
    index = {}
    for s in model["slots"]:
        for o in s.options:
            index.setdefault((o.cid, o.section), (s, o))
    picked = []
    for item in selection:
        cid = item.get("id")
        if cid is None:
            c = _course_for(timetable, item["code"], item["section"])
            cid = c["id"] if c else item["code"]
        hit = index.get((cid, item["section"]))
        if hit is None:
            return {"error": "%s-%s is not a course of this student's model" % (item["code"], item["section"])}
        picked.append(hit)
    meetings = [m for _, o in picked for m in o.meetings]
    days, gaps = day_gaps(meetings) if meetings else (0, 0)
    count = sum(1 for s, _ in picked if s.counts)
    wanted = sum(o.wanted for _, o in picked)
    ects = sum(o.ects for _, o in picked)
    prefs = sum(o.prefs for _, o in picked)
    low = sum(o.low for _, o in picked)
    key = _key(objective, count, ects, prefs, days, gaps, low, floor, wanted)
    return {"courses": len(picked), "placed": sum(1 for s, _ in picked if s.kind != "optional"),
            "ects": ects, "load": sum(o.load for _, o in picked), "load_cap": model["cap"], "prefs": prefs,
            "days": days, "gaps": round(gaps / 60.0, 2), "key": list(key)}


def compare(ours, base, objective=DEFAULT_OBJECTIVE, floor=True):
    """'ours better on <key>', 'baseline better on <key>' or 'equal on every key' (first differing position)."""
    names = key_names(objective, floor)
    for name, a, b in zip(names, ours["key"], base["key"]):
        if a != b:
            return ("ours" if a > b else "baseline", name)
    return (None, None)


# ---------------------------------------------------------------- validator (black box)
def validate(profile_path, selection, html_path):
    """Run the independent validator on one selection; returns (valid, violations) or (None, error text)."""
    fd, sel_path = tempfile.mkstemp(suffix=".json", prefix="baseline_sel_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"selection": selection}, f, ensure_ascii=False)
    try:
        r = subprocess.run([sys.executable, VALIDATOR, "--profile", profile_path, "--selection", sel_path,
                            "--html", html_path], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=CHILD_ENV)
        try:
            d = json.loads(r.stdout or "")
        except ValueError:
            return None, ["validator gave no JSON (exit %d): %s" % (r.returncode, (r.stderr or "").strip()[-200:])]
        return bool(d.get("valid")), list(d.get("violations") or [])
    finally:
        os.remove(sel_path)


# ---------------------------------------------------------------- one student
def run_one(timetable, profile_path, html_path, objective=DEFAULT_OBJECTIVE):
    """Our selection, the baseline, both scores, the winner and the baseline's validator verdict."""
    with open(profile_path, encoding="utf-8") as f:
        profile = json.load(f)
    t0 = time.time()
    res = solve(timetable, profile, objective)
    out = {"profile": os.path.basename(profile_path), "objective": list(objective), "feasible": res["feasible"]}
    if not res["feasible"]:
        out["reason"] = res.get("reason", "")
        return out
    ours_sel = [{"code": x["code"], "section": x["section"]} for x in res["selection"]]
    base = baseline(timetable, profile, res["selection"])
    out["selection"] = ours_sel
    out["ours"] = score(timetable, profile, ours_sel, objective)
    out["ours_matches_solver"] = all(out["ours"].get(k) == v for k, v in res["score"].items())
    out["baseline"] = _judge(timetable, profile, out["ours"], base, objective)
    out["winner"], out["decided_on"] = out["baseline"].get("winner"), out["baseline"].get("decided_on")
    req = baseline_required(timetable, profile)
    out["baseline_required"] = _judge(timetable, profile, out["ours"], req, objective)
    out["seconds"] = round(time.time() - t0, 3)      # solve + both baselines + scoring (validator excluded)
    for key, b in (("baseline", base), ("baseline_required", req)):
        if b["feasible"]:
            valid, viol = validate(profile_path, b["selection"], html_path)
            out[key]["valid"], out[key]["violations"] = valid, viol
    return out


def _judge(timetable, profile, ours, base, objective):
    """Score one baseline with our objective and compare it with ours (validator added by the caller)."""
    if not base["feasible"]:
        return {"feasible": False, "reason": base["reason"]}
    sel = [{"code": x["code"], "id": x["id"], "section": x["section"]} for x in base["selection"]]
    out = {"feasible": True, "selection": sel, "score": score(timetable, profile, sel, objective)}
    for k in ("dropped", "short", "unfilled"):
        if k in base:
            out[k] = base[k]
    if "error" in out["score"]:
        out["winner"], out["decided_on"] = None, "not scored: " + out["score"]["error"]
    else:
        out["winner"], out["decided_on"] = compare(ours, out["score"], objective)
    return out


def _sel_text(sel):
    return ", ".join("%s-%s" % (x["code"], x["section"]) for x in sel) or "(empty)"


def _score_text(s):
    if "error" in s:
        return "not scored: %s" % s["error"]
    return "ects %s, prefs %s, days %s, gaps %s" % (s["ects"], s["prefs"], s["days"], s["gaps"])


def _viol_text(v):
    if isinstance(v, dict):
        return "%s: %s" % (v.get("check", "?"), v.get("detail", ""))
    return str(v)


def _wrap(line, width=120, indent="           "):
    """TESTS.md lines are at most 120 characters: wrap at ", " or "; " with a hanging indent."""
    out = []
    while len(line) > width:
        cut = max(line.rfind(", ", 0, width - 1), line.rfind("; ", 0, width - 1))
        if cut <= len(indent):
            break
        out.append(line[:cut + 1])
        line = indent + line[cut + 2:]
    return out + [line]


def text_block(r):
    """The TESTS.md lines for one student (each at most 120 characters)."""
    return [w for line in _text_lines(r) for w in _wrap(line)]


def _text_lines(r):
    lines = ["## %s (objective %s)" % (r["profile"], ",".join(r["objective"]))]
    if not r["feasible"]:
        return lines + ["Selection: infeasible (%s)" % r.get("reason", "")]
    lines.append("Selection: %s" % _sel_text(r["selection"]))
    b = r["baseline"]
    if not b["feasible"]:
        return lines + ["Baseline: none (%s)" % b["reason"]]
    lines.append("Baseline: %s" % _sel_text(b["selection"]))
    lines.append("Scores: ours (%s) vs baseline (%s); %s" % (_score_text(r["ours"]), _score_text(b["score"]),
                                                            _verdict(b)))
    lines.append("Baseline valid: %s" % _valid_text(b))
    q = r.get("baseline_required")
    if q is None:
        return lines
    if not q["feasible"]:
        return lines + ["Baseline (required, no wishes): none (%s)" % q["reason"]]
    lines.append("Baseline (required, no wishes): %s" % _sel_text(q["selection"]))
    extra = ["dropped %s" % "; ".join("%s (%s)" % (d["code"], d["reason"]) for d in q["dropped"])] \
        if q.get("dropped") else []
    extra += ["elective quota short: %s" % ", ".join(q["short"])] if q.get("short") else []
    if extra:
        lines.append("  Required baseline: %s" % "; ".join(extra))
    lines.append("  Scores: ours vs required baseline (%s); %s" % (_score_text(q["score"]), _verdict(q)))
    lines.append("  Required baseline valid: %s" % _valid_text(q))
    return lines


def compact_block(r):
    """--compact (TESTS.md space): "Baseline:" and "Scores:" lines, then one "Required baseline:" line."""
    lines = []
    b = r.get("baseline")
    if not r["feasible"]:
        lines.append("Baseline: none (our selection is infeasible: %s)" % r.get("reason", ""))
    elif not b["feasible"]:
        lines.append("Baseline: none (%s)" % b["reason"])
    else:
        lines.append("Baseline: %s" % _sel_text(b["selection"]))
        lines.append("Scores: ours (%s) vs baseline (%s); %s"
                     % (_score_text(r["ours"]), _score_text(b["score"]), _verdict(b)))
    q = r.get("baseline_required")
    if q is not None:
        if not q["feasible"]:
            lines.append("Required baseline: none (%s)" % q["reason"])
        else:
            lines.append("Required baseline: %s; %s; valid %s"
                         % (_sel_text(q["selection"]), _verdict(q), "yes" if q.get("valid") else "no"))
    return [w for line in lines for w in _wrap(line)]


def _verdict(b):
    """Who wins on our objective; an invalid baseline is always named (M79 review: a win by breaking a hard
    wish must not read like a fair win)."""
    if b["winner"] is None:
        text = b["decided_on"] or "equal on every key"
    else:
        text = "%s better on %s" % (b["winner"], b["decided_on"])
    if b.get("valid") is False:
        checks = []
        for v in b.get("violations") or []:
            c = v.get("check", "?") if isinstance(v, dict) else str(v)
            if c not in checks:
                checks.append(c)
        if b["winner"] is None and not b["decided_on"]:
            text = "equal"
        text += ", but baseline INVALID (%s)" % ", ".join(checks)
    return text


def _valid_text(b):
    if b.get("valid") is None:
        return "unknown (%s)" % "; ".join(str(v) for v in b.get("violations") or [])
    if b["valid"]:
        return "yes"
    return "no (%s)" % "; ".join(_viol_text(v) for v in b["violations"])


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compare our selection with two wish-blind baselines.")
    ap.add_argument("--url", default=DEFAULT_URL, help="timetable page link (fetched once)")
    ap.add_argument("--profile", help="one student profile (JSON)")
    ap.add_argument("--all", metavar="DIR", help="every *_profile.json in DIR, one block each")
    ap.add_argument("--objective", default=",".join(DEFAULT_OBJECTIVE), help="e.g. ects,prefs,compact")
    ap.add_argument("--json", action="store_true", help="machine output (a JSON list)")
    ap.add_argument("--compact", action="store_true",
                    help="TESTS.md form: Baseline, Scores and one Required baseline line per student")
    args = ap.parse_args(argv)
    if bool(args.profile) == bool(args.all):
        ap.error("give exactly one of --profile FILE or --all DIR")
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    objective = [o.strip().lower() for o in args.objective.split(",") if o.strip()]
    paths = [args.profile] if args.profile else sorted(glob.glob(os.path.join(args.all, "*_profile.json")))
    if not paths:
        print("error: no *_profile.json in %s" % args.all, file=sys.stderr)
        return 2
    html = page_parser.fetch(args.url)                    # the only network access
    timetable = page_parser.parse_html(html, args.url)
    fd, html_path = tempfile.mkstemp(suffix=".html", prefix="baseline_page_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(html)
    try:
        results = [run_one(timetable, p, html_path, objective) for p in paths]
    finally:
        os.remove(html_path)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    elif args.compact:
        print("\n".join(line for r in results for line in compact_block(r)))
    else:
        print("\n\n".join("\n".join(text_block(r)) for r in results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
