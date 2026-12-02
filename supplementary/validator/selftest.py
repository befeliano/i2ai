"""Hand-made selections: one valid, each invalid one breaks exactly one rule on purpose.

Run:  python selftest.py            (fetches the live page)
      python selftest.py --html F   (offline, git-ignored scratch copy)
Exit code 0 only if every case gets the expected verdict and the expected check fires.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import os
import sys
import tempfile

import page_reader
import validate as validate_cli
from checks import validate
from validate import validate_selection

# A clash-free 1st-year (spring, 2024 curriculum) selection built by hand from the page times.
# Back-to-back meetings on purpose: 152112011-A Thu 09-11 and 152112017-B-P2 Thu 11-13 must not clash.
VALID = ["152112020-A", "152112006-B", "152112014-A", "152112017-B", "152112005-A", "152112019-A",
         "152112011-A", "151012214-E", "151012209-F", "*-A"]
STUDENT = {"year": 1, "curriculum": "2024", "gpa": 2.5, "unavailable": [], "avoid_courses": [],
           "avoid_instructors": [], "retakes": []}


def swap(sel, old, new):
    return [new if k == old else k for k in sel]


def cases(meetings):
    lab_teacher = next(m["instructor"] for m in meetings if m["key"] == "152112011-A")
    s = dict(STUDENT)
    return [
        # name, selection, student, expected valid, check that must fire
        ("valid 1st-year selection", VALID, s, True, None),
        ("section not on page", VALID + ["152112020-C"], s, False, "section_exists"),
        ("hour overlap Mon 10-12 in 9-12", swap(VALID, "152112006-B", "152112006-A"), s, False, "no_overlap"),
        ("minute overlap Fri 15:30 vs 14-16", VALID + ["152116028-A"], s, False, "no_overlap"),
        # Contract v1.0 collapses P1/P2 into one section, so this case can only come from a raw meeting key.
        ("split section, P2 missing", swap(VALID, "152112017-B", "152112017-B-P1"), s, False, "parts_together"),
        ("two sections of one course", VALID + ["152112014-B"], s, False, "one_section_per_course"),
        ("unavailable Mon 09:00-10:00", VALID,
         {**s, "unavailable": [{"day": "Mon", "start": "09:00", "end": "10:00"}]}, False, "unavailable_avoided"),
        ("unavailable touching edge only", VALID,
         {**s, "unavailable": [{"day": "Mon", "start": "12:00", "end": "13:00"}]}, True, None),
        ("unwanted course", VALID, {**s, "avoid_courses": ["152112014"]}, False, "unwanted_absent"),
        ("unwanted instructor", VALID, {**s, "avoid_instructors": [lab_teacher.split()[-1]]},
         False, "unwanted_absent"),
        ("retake not placed", VALID, {**s, "retakes": ["152114021"]}, False, "retake_placed"),
        ("retake placed", VALID, {**s, "retakes": ["152112020"]}, True, None),
        ("retake placed, but 33 ECTS > cap 30", VALID + ["152114021-A"], {**s, "retakes": ["152114021"]},
         False, "load_cap"),
        ("Turkish II and special Turkish II", VALID + ["151012213-A"], s, False, "no_equivalent_double"),
        ("38 ECTS, gpa 2.5 (cap 30)", VALID + ["152114004-A", "152114021-A"], s, False, "load_cap"),
        ("38 ECTS, gpa 3.5 (cap 45)", VALID + ["152114004-A", "152114021-A"], {**s, "gpa": 3.5}, True, None),
        ("38 ECTS, gpa exactly 3.00 (cap 45)", VALID + ["152114004-A", "152114021-A"], {**s, "gpa": 3.0},
         True, None),
        ("38 ECTS, gpa 2.99 (cap 30)", VALID + ["152114004-A", "152114021-A"], {**s, "gpa": 2.99},
         False, "load_cap"),
        ("38 ECTS, no gpa in profile (cap 30)", VALID + ["152114004-A", "152114021-A"],
         {k: v for k, v in s.items() if k != "gpa"}, False, "load_cap"),
        # No ECTS on the page -> T+U hours: base 27 + *-A (2+0) = 29; + graduate 503012601 (3+0) = 32 > 30.
        ("graduate course counted by T+U hours", VALID + ["503012601-A"], s, False, "load_cap"),
        ("same, gpa 3.0 (cap 45)", VALID + ["503012601-A"], {**s, "gpa": 3.0}, True, None),
        ("excluded (passed) course selected", VALID, {**s, "exclude": ["152112019"]}, False, "exclude_absent"),
        ("excluded course not selected", VALID, {**s, "exclude": ["152114021"]}, True, None),
        # no curriculum -> 2024: the special Turkish II section exists only in the 2024 template
        ("no curriculum, twins still caught (2024 default)", VALID + ["151012213-A"],
         {k: v for k, v in s.items() if k != "curriculum"}, False, "no_equivalent_double"),
    ]


def as_doc(keys):
    """Page keys -> contract selection document ("*-A" -> code "*", section "A")."""
    return {"selection": [dict(zip(("code", "section"), k.split("-", 1))) for k in keys]}


def function_cases(meetings, html):
    """validate_selection(): the function the tool calls. Same verdicts as validate()."""
    s = dict(STUDENT)
    yield "fn: valid doc, meetings given", validate_selection(as_doc(VALID), s, meetings=meetings), True, None
    yield ("fn: invalid doc (twin + unknown section), meetings given",
           validate_selection(as_doc(VALID + ["151012213-A", "152112020-C"]), s, meetings=meetings),
           False, "no_equivalent_double")
    yield ("fn: valid doc, page read by the function" + (" (html)" if html else " (live)"),
           validate_selection(as_doc(VALID), s, html_file=html), True, None)


# Page-change drill (B1, B2): tiny inline pages; the reader must refuse them with a clear message.
_CARD = ('<div class="course-card" data-key="152112017-A-P1" data-orig-day="{day}" data-orig-time="9" '
         'data-span="2" data-ders="152112017 Test" data-hoca="x" data-sinif="1"></div>')
READ_ERROR_PAGES = [
    # name, html, text the error must contain
    ("unknown day name on a card", f"<html><body>{_CARD.format(day='Cumartesi')}</body></html>",
     ["152112017-A-P1", "Cumartesi"]),
    ("page with 0 course cards", "<html><body><p>moved</p></body></html>", ["no course cards found on the page"]),
]


def read_error_cases():
    """Yield (name, ok, detail): parse() raises PageReadError naming the problem, and the CLI exits 2 with
    exactly one 'error: ...' line on stderr. The HTML goes to a temp file outside the repo, deleted after."""
    here = os.path.dirname(os.path.abspath(__file__))
    prof, sel = (os.path.join(here, "examples", f) for f in ("profile_y1.json", "selection_valid.json"))
    yield ("reader: real-looking card still parses",
           page_reader.parse(_CARD.format(day="Cuma"))[0]["day"] == "Fri", "day Cuma -> Fri")
    for name, page, must in READ_ERROR_PAGES:
        try:
            page_reader.parse(page)
            msg, ok = "no error raised", False
        except page_reader.PageReadError as e:
            msg, ok = str(e), all(m in str(e) for m in must)
        yield f"reader: {name}", ok, msg
        fd, path = tempfile.mkstemp(suffix=".html")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(page)
            err, out = io.StringIO(), io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
                code = validate_cli.main(["--profile", prof, "--selection", sel, "--html", path])
        finally:
            os.remove(path)
        lines = err.getvalue().splitlines()
        ok = code == 2 and len(lines) == 1 and lines[0].startswith("error: ") and all(m in lines[0] for m in must)
        yield f"cli: {name} -> exit 2", ok, f"exit {code}; stderr {lines!r}"[:150]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", help="offline scratch copy of the page (tests only)")
    args = ap.parse_args()
    meetings = page_reader.load(html_file=args.html)
    failed = 0
    runs = [(n, validate(sel, st, meetings), v, c) for n, sel, st, v, c in cases(meetings)]
    runs += list(function_cases(meetings, args.html))
    for name, r, want_valid, want_check in runs:
        fired = {v["check"] for v in r["violations"]}
        ok = r["valid"] == want_valid and (want_check is None or want_check in fired)
        failed += not ok
        verdict = "valid" if r["valid"] else "invalid"
        why = "; ".join(v["detail"] for v in r["violations"])[:150]
        print(f"{'PASS' if ok else 'FAIL'} | {name} | {verdict} | {why}")
    for name, ok, detail in read_error_cases():
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'} | {name} | {detail}")
    print(f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
