"""Command-line entry point: timetable link + one JSON student profile -> course selection.

Run from supplementary/:
    python -m module.cli --profile examples/profile_example.json [--url URL]
                         [--objective ects,prefs,compact] [--json] [--out FILE]

Contract: supplementary/contracts/CONTRACT.md (section 2 = profile, section 3 = selection).
Exit codes: 0 ok, 2 bad arguments or profile, 3 page unreachable or unreadable, 4 no valid selection.
"""
import argparse
import json
import re
import sys
import unicodedata
import warnings

DEFAULT_URL = "https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html"
OBJECTIVE_TERMS = ("ects", "prefs", "compact")
DEFAULT_OBJECTIVE = "ects,prefs,compact"
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
YEARS = (1, 2, 3, 4, "YL", "Dk")
CURRICULA = ("2024", "2021")
DEFAULT_CURRICULUM = "2024"
LIST_FIELDS = ("retakes", "exclude", "avoid_courses", "avoid_instructors",
               "want_courses", "want_instructors", "extra_courses")
CODE_FIELDS = ("retakes", "exclude", "want_courses", "extra_courses")  # avoid_courses: code or name substring
# Codes in these fields must be on the page; exclude may name courses not offered this term.
STRICT_CODE_FIELDS = ("retakes", "want_courses", "extra_courses")
KNOWN_FIELDS = ("year", "curriculum", "gpa", "unavailable", "electives") + LIST_FIELDS
ECTS_CAP, ECTS_CAP_HIGH_GPA, HIGH_GPA = 30, 45, 3.00  # load cap (DECISIONS.md, M40 13:52)
HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")
CODE = re.compile(r"^(\d{6,12}|\*(@\S+)?)$")

EXIT_INPUT, EXIT_PAGE, EXIT_INFEASIBLE = 2, 3, 4


class CliError(Exception):
    """A user-facing error: one line on stderr, then exit with `code`."""

    def __init__(self, message, code):
        Exception.__init__(self, message)
        self.code = code


def fail(message):
    raise CliError("profile: " + message, EXIT_INPUT)


def parse_objective(text):
    """'ects,prefs,compact' -> ('ects', 'prefs', 'compact'); any non-empty order of known terms."""
    terms = tuple(t.strip().lower() for t in text.split(",") if t.strip())
    if not terms:
        raise CliError("--objective: empty; use e.g. " + DEFAULT_OBJECTIVE, EXIT_INPUT)
    for t in terms:
        if t not in OBJECTIVE_TERMS:
            raise CliError("--objective: unknown term '%s' (allowed: %s)" % (t, ", ".join(OBJECTIVE_TERMS)),
                           EXIT_INPUT)
    if len(set(terms)) != len(terms):
        raise CliError("--objective: a term is repeated in '%s'" % text, EXIT_INPUT)
    return terms


def to_minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def norm(text):
    """Comparison key for Turkish group names: drop combining dots, casefold, collapse spaces."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.casefold().replace("ı", "i").split())


def load_profile(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        raise CliError("profile: cannot read %s (%s)" % (path, exc.strerror or exc), EXIT_INPUT)
    except ValueError as exc:
        raise CliError("profile: %s is not valid JSON (%s)" % (path, exc), EXIT_INPUT)
    return validate_profile(data)


def validate_profile(data):
    """Check fields and types (contract section 2); return a copy with defaults filled in."""
    if not isinstance(data, dict):
        fail("top level must be a JSON object")
    unknown = sorted(k for k in data if k not in KNOWN_FIELDS)
    if unknown:
        fail("unknown field(s) %s (allowed: %s)" % (", ".join(unknown), ", ".join(KNOWN_FIELDS)))
    if "year" not in data:
        fail("missing required field 'year'")

    p = {}
    year = data["year"]
    if isinstance(year, bool) or year not in YEARS:
        fail("'year' must be 1, 2, 3, 4, \"YL\" or \"Dk\", got %s" % json.dumps(year))
    p["year"] = year
    raw = data.get("curriculum", DEFAULT_CURRICULUM)  # optional; default 2024 (DECISIONS 14:03)
    curriculum = str(raw) if isinstance(raw, (str, int)) and not isinstance(raw, bool) else None
    if curriculum not in CURRICULA:
        fail("'curriculum' must be \"2024\" or \"2021\", got %s" % json.dumps(raw))
    p["curriculum"] = curriculum
    gpa = data.get("gpa")
    if gpa is not None:
        if isinstance(gpa, bool) or not isinstance(gpa, (int, float)) or not 0.0 <= gpa <= 4.0:
            fail("'gpa' must be a number from 0.00 to 4.00 or null, got %s" % json.dumps(gpa))
        gpa = float(gpa)
    p["gpa"] = gpa

    for field in LIST_FIELDS:
        value = data.get(field, [])
        if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
            fail("'%s' must be a list of non-empty strings" % field)
        value = [v.strip() for v in value]
        if field in CODE_FIELDS:
            for v in value:
                if not CODE.match(v):
                    fail("'%s' has '%s', which is not a course code (digits, e.g. 152112017)" % (field, v))
        p[field] = value

    slots = data.get("unavailable", [])
    if not isinstance(slots, list):
        fail("'unavailable' must be a list of {\"day\", \"start\", \"end\"} objects")
    p["unavailable"] = []
    for i, slot in enumerate(slots):
        where = "unavailable[%d]" % i
        if not isinstance(slot, dict) or set(slot) != {"day", "start", "end"}:
            fail("%s must have exactly the keys day, start, end" % where)
        if slot["day"] not in DAYS:
            fail("%s.day must be one of %s, got %s" % (where, " ".join(DAYS), json.dumps(slot["day"])))
        for key in ("start", "end"):
            if not isinstance(slot[key], str) or not HHMM.match(slot[key]):
                fail("%s.%s must be HH:MM (24h), got %s" % (where, key, json.dumps(slot[key])))
        if to_minutes(slot["start"]) >= to_minutes(slot["end"]):
            fail("%s: start %s is not before end %s" % (where, slot["start"], slot["end"]))
        p["unavailable"].append({"day": slot["day"], "start": slot["start"], "end": slot["end"]})

    electives = data.get("electives", {})
    if not isinstance(electives, dict):
        fail("'electives' must be an object {\"group name\": count}")
    for group, count in electives.items():
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            fail("electives['%s'] must be a whole number >= 0, got %s" % (group, json.dumps(count)))
    p["electives"] = dict(electives)

    both = set(p["retakes"]) & (set(p["exclude"]) | set(p["avoid_courses"]))
    if both:
        fail("course(s) %s are both a retake and excluded/avoided" % ", ".join(sorted(both)))
    return p


def check_against_timetable(profile, timetable):
    """Unknown codes / elective groups -> error; canonicalise group names to the page's spelling."""
    codes = set()
    for course in timetable.get("courses", []):
        codes.add(course.get("code"))
        codes.add(course.get("id"))
    for field in STRICT_CODE_FIELDS:
        for code in profile[field]:
            if code not in codes:
                raise CliError("profile: '%s' has unknown course code %s (not on the timetable page)"
                               % (field, code), EXIT_INPUT)
    for field in ("exclude",):
        missing = [c for c in profile[field] if c not in codes]
        if missing:
            print("note: %s %s not on this page; ignored" % (field, ", ".join(missing)), file=sys.stderr)

    groups = {}
    for name in timetable.get("elective_group_members", {}):
        groups[norm(name)] = name
    for course in timetable.get("courses", []):
        for name in course.get("elective_groups", []):
            groups.setdefault(norm(name), name)
    canonical = {}
    for name, count in profile["electives"].items():
        key = norm(name)
        if key not in groups:
            known = ", ".join(sorted(set(groups.values()))) or "none"
            raise CliError("profile: unknown elective group '%s' (page has: %s)" % (name, known), EXIT_INPUT)
        canonical[groups[key]] = canonical.get(groups[key], 0) + count
    profile = dict(profile)
    profile["electives"] = canonical
    return profile


def ects_cap(gpa):
    """30 ECTS; 45 when gpa >= 3.00; no gpa -> 30."""
    return ECTS_CAP_HIGH_GPA if gpa is not None and gpa >= HIGH_GPA else ECTS_CAP


def hhmm(minutes):
    return "%02d:%02d" % (minutes // 60, minutes % 60)


def render(result, profile, timetable):
    """Readable text: chosen courses, then the week day by day, then what was left out."""
    out = []
    names = {}
    for course in timetable.get("courses", []):
        names[course.get("code")] = course.get("name", "")
    sel = result.get("selection", [])
    out.append("Source : %s" % timetable.get("source_url", "?"))
    gpa = profile.get("gpa")
    out.append("Student: year %s, curriculum %s, gpa %s, ECTS cap %d | objective: %s"
               % (profile["year"], profile["curriculum"], "-" if gpa is None else "%.2f" % gpa,
                  ects_cap(gpa), " > ".join(result.get("objective", []))))
    out.append("")
    out.append("Selected courses (%d)" % len(sel))
    out.append("  %-11s %-4s %4s  %s" % ("Code", "Sec", "ECTS", "Name"))
    total = 0
    for item in sel:
        ects = item.get("ects")
        if isinstance(ects, (int, float)):
            total += ects
        tag = "  [retake]" if item.get("code") in profile["retakes"] else ""
        out.append("  %-11s %-4s %4s  %s%s" % (item.get("code"), item.get("section"),
                                              "-" if ects is None else ects,
                                              item.get("name") or names.get(item.get("code"), ""), tag))
    out.append("  %-11s %-4s %4s" % ("total", "", total))
    out.append("")
    out.append("Weekly timetable")
    week = dict((d, []) for d in DAYS)
    for item in sel:
        for m in item.get("meetings", []):
            week.setdefault(m.get("day"), []).append((m.get("start", 0), m.get("end", 0), item))
    for day in DAYS:
        rows = sorted(week.get(day, []), key=lambda r: (r[0], r[1]))
        if not rows:
            out.append("  %s  -" % day)
            continue
        for i, (start, end, item) in enumerate(rows):
            label = day if i == 0 else ""
            out.append("  %-3s  %s-%s  %s-%s  %s" % (label, hhmm(start), hhmm(end), item.get("code"),
                                                     item.get("section"), item.get("name", "")))
    not_placed = result.get("not_placed", [])
    if not_placed:
        out.append("")
        out.append("Not placed (%d)" % len(not_placed))
        for item in not_placed:
            out.append("  %-11s %s" % (item.get("code"), item.get("reason", "")))
    notes = result.get("notes") or []
    if notes:
        out.append("")
        out.append("Notes (%d)" % len(notes))
        for note in notes:
            out.append("  " + (note if isinstance(note, str) else json.dumps(note, ensure_ascii=False)))
    score = result.get("score")
    if score:
        out.append("")
        out.append("Score: " + ", ".join("%s=%s" % (k, v) for k, v in score.items()))
    return "\n".join(out)


def build_arg_parser():
    ap = argparse.ArgumentParser(prog="python -m module.cli",
                                 description="Pick courses and sections from the live timetable page.")
    ap.add_argument("--url", default=DEFAULT_URL, help="timetable page link (default: 2026-27 spring page)")
    ap.add_argument("--profile", required=True, help="student profile JSON file (CONTRACT.md section 2)")
    ap.add_argument("--objective", default=DEFAULT_OBJECTIVE,
                    help="lexicographic order of ects,prefs,compact (default: %(default)s)")
    ap.add_argument("--json", action="store_true", help="print the selection JSON instead of the table")
    ap.add_argument("--out", metavar="FILE", help="also write the selection JSON to FILE")
    ap.add_argument("--debug", action="store_true", help="show a full traceback on internal errors")
    return ap


def run(argv=None):
    args = build_arg_parser().parse_args(argv)
    objective = parse_objective(args.objective)
    profile = load_profile(args.profile)

    # macOS system Python links LibreSSL; urllib3 warns on import although HTTPS works fine.
    warnings.filterwarnings("ignore", message="urllib3 v2 only supports OpenSSL")
    try:
        from module import parser, solver
    except ImportError as exc:
        raise CliError("internal: cannot import parser/solver (%s)" % exc, EXIT_PAGE)

    try:
        timetable = parser.parse(args.url)
    except Exception as exc:  # network errors, HTTP errors, unexpected page layout
        raise CliError("page: cannot read timetable from %s (%s: %s)"
                       % (args.url, type(exc).__name__, str(exc).splitlines()[0] if str(exc) else ""),
                       EXIT_PAGE)
    if not timetable.get("courses"):
        raise CliError("page: no courses found at %s (is this a timetable page?)" % args.url, EXIT_PAGE)

    profile = check_against_timetable(profile, timetable)
    try:
        result = solver.solve(timetable, profile, objective=objective)
    except ValueError as exc:
        raise CliError("no valid selection: %s" % exc, EXIT_INFEASIBLE)
    except Exception as exc:
        if args.debug:
            raise
        raise CliError("internal: solver failed (%s: %s); rerun with --debug" % (type(exc).__name__, exc), 1)

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
        except OSError as exc:
            raise CliError("cannot write %s (%s)" % (args.out, exc.strerror or exc), EXIT_INPUT)
    print(text if args.json else render(result, profile, timetable))

    if not result.get("feasible", True):
        reasons = "; ".join("%s: %s" % (n.get("code"), n.get("reason", "")) for n in result.get("not_placed", []))
        raise CliError("no valid selection for this profile" + (" (%s)" % reasons if reasons else ""),
                       EXIT_INFEASIBLE)
    return 0


def main(argv=None):
    try:
        return run(argv)
    except CliError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return exc.code
    except KeyboardInterrupt:
        print("error: interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
