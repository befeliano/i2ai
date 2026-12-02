"""Mutation test for the REPORT "Checks" section: do the independent checks catch a broken solver?

Each mutant is a labelled copy of module/solver.py with one deliberate bug, made in a temp dir
(module/solver.py itself is never edited). Every mutant is run on member B's test profiles
(tests_students/T*_profile.json) and on examples/*.json, and every output is judged by member B's
validator (validator/validate.py, run as a black box). A mutant is "killed" if at least one run is
judged invalid; otherwise it "survived".

The page is fetched live once per run (module.parser.parse) and that copy is given to every mutant,
so all mutants see the same data; the validator fetches the page itself.

Usage (from supplementary/):  ../.venv/bin/python mutation/run_mutants.py [--only M1,M3] [--extra GLOB]
Proposed profiles (not member B's tests) in mutation/profiles/prop_*.json are run by default and marked
"x:" in the table; --extra GLOB replaces that set, --extra '' drops it.
Output: a table on stdout; per-run files in data/raw/mutation/ (git-ignored).
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # supplementary/
SOLVER = os.path.join(ROOT, "module", "solver.py")
VALIDATOR = os.path.join(ROOT, "validator", "validate.py")
OUT = os.path.join(ROOT, "data", "raw", "mutation")
PY = sys.executable
ENC = dict(encoding="utf-8", errors="replace")       # Windows: never rely on the console code page
CHILD_ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


def run(cmd, cwd):
    """Run a child Python process with UTF-8 I/O; stdout/stderr are always strings (never None)."""
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=CHILD_ENV, **ENC)
    return r.returncode, r.stdout or "", r.stderr or ""

# label, description, [(exact text in solver.py, replacement)]; each text must occur exactly once
MUTANTS = [
    ("M0", "original solver (control: must survive)", []),
    ("M1", "clash check between chosen sections switched off",
     [("if any(overlaps(a, b) for a in o.meetings for b in meetings):",
       "if False:")]),
    ("M2", "overlap off-by-one: end inclusive, back-to-back meetings treated as a clash",
     [('return a["day"] == b["day"] and a["start"] < b["end"] and b["start"] < a["end"]',
       'return a["day"] == b["day"] and a["start"] <= b["end"] and b["start"] <= a["end"]')]),
    ("M3", "load cap 31 instead of 30",
     [("    cap = 30\n", "    cap = 31\n")]),
    ("M4", "retake not forced (the search may skip a retake slot)",
     [('        if s.kind != "retake":\n            rec(i + 1)', '        if True:\n            rec(i + 1)')]),
    ("M5", "unavailable hours ignored",
     [("            if bad:\n", "            if False:\n")]),
    ("M6", "avoid_instructors ignores rotation partners",
     [('    return list(section.get("instructors") or []) + list(section.get("rotation_with") or [])',
       '    return list(section.get("instructors") or [])')]),
    ("M7", "equivalent courses (same curriculum group) may both be taken",
     [('        key = fold(tpl.get("group")) or c["id"]', '        key = c["id"]')]),
    ("M8", "P1/P2: only the first meeting of a section is kept",
     [('for m in section.get("meetings", [])]', 'for m in section.get("meetings", [])[:1]]')]),
]


def runs(extra=()):
    """(name, profile path, objective) for every test run; `extra` = more profile files (proposals)."""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "tests_students", "T*_profile.json"))):
        name = os.path.basename(p)[:-len("_profile.json")]
        out.append((name, p, "ects,prefs,compact"))
        if name.startswith("T7"):             # T7.md: run twice, objective changes
            out.append((name + "p", p, "prefs,ects,compact"))
    for p in sorted(glob.glob(os.path.join(ROOT, "examples", "*.json"))):
        out.append((os.path.basename(p)[:-5], p, "ects,prefs,compact"))
    for p in extra:
        out.append(("x:" + os.path.basename(p)[:-5], os.path.abspath(p), "ects,prefs,compact"))
    return out


def make_mutant(tmp, label, edits):
    with open(SOLVER, **ENC) as f:
        src = f.read()
    for old, new in edits:
        n = src.count(old)
        if n != 1:
            raise SystemExit("%s: pattern found %d times (solver changed?): %r" % (label, n, old[:60]))
        src = src.replace(old, new)
    d = os.path.join(tmp, label, "module")
    os.makedirs(d)
    open(os.path.join(d, "__init__.py"), "w", **ENC).close()
    with open(os.path.join(d, "solver.py"), "w", **ENC) as f:
        f.write(src)
    return os.path.dirname(d)


def main(argv):
    for stream in (sys.stdout, sys.stderr):  # Turkish names in the table on a cp1252/cp857 console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    pattern = os.path.join(HERE, "profiles", "prop_*.json")    # proposed profiles (default)
    if "--extra" in argv:
        pattern = argv[argv.index("--extra") + 1]
    extra = sorted(glob.glob(pattern)) if pattern else []
    sys.path.insert(0, ROOT)
    from module import parser                 # live fetch, once
    from module.cli import DEFAULT_URL
    os.makedirs(OUT, exist_ok=True)
    tt_path = os.path.join(OUT, "timetable.json")
    with open(tt_path, "w", **ENC) as f:
        json.dump(parser.parse(DEFAULT_URL), f, ensure_ascii=False)
    tmp = tempfile.mkdtemp(prefix="mutants_")
    rows = []
    try:
        for label, desc, edits in MUTANTS:
            if only and label not in only:
                continue
            home = make_mutant(tmp, label, edits)
            kills, notes = [], []
            for name, prof, obj in runs(extra):
                sel = os.path.join(OUT, "%s_%s.json" % (label, name.replace(":", "_")))
                code, out, err = run([PY, "-m", "module.solver", tt_path, prof, obj], home)
                with open(sel, "w", **ENC) as f:
                    f.write(out)
                try:
                    res = json.loads(out) if code == 0 else None
                except ValueError:
                    res = None
                if res is None:
                    last = (err.strip().splitlines() or ["exit %d, no JSON" % code])[-1]
                    kills.append("%s: solver crashed (%s)" % (name, last[:80]))
                    continue
                if not res.get("feasible"):
                    notes.append("%s: infeasible (%s)" % (name, res.get("reason", "")[:60]))
                vcode, vout, verr = run([PY, VALIDATOR, "--profile", prof, "--selection", sel], ROOT)
                with open(sel[:-5] + ".val.json", "w", **ENC) as f:
                    f.write(vout + verr)
                try:
                    vd = json.loads(vout)
                except ValueError:
                    kills.append("%s: validator gave no JSON (exit %d)" % (name, vcode))
                    continue
                if not vd.get("valid"):
                    viol = vd.get("violations") or ["?"]
                    kills.append("%s: %s" % (name, str(viol[0])[:110]))
            rows.append((label, desc, kills, notes))
            print("%s %s: %s" % (label, "KILLED" if kills else "survived", "; ".join(kills[:2]) or "-"),
                  file=sys.stderr)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("| mutant | description | result | killed by (profile: first violation) |")
    print("|---|---|---|---|")
    for label, desc, kills, notes in rows:
        res = "KILLED (%d runs)" % len(kills) if kills else "survived"
        print("| %s | %s | %s | %s |" % (label, desc, res, "<br>".join(kills) or "-"))
    print("\nruns per mutant: %s" % ", ".join(n for n, _, _ in runs(extra)))
    for label, desc, kills, notes in rows:
        if notes:
            print("%s notes: %s" % (label, "; ".join(notes)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
