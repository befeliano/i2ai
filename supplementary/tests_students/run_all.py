"""Run every TESTS.md student through the module and the independent validator, compare with expected.json.

From supplementary/:  ..\\.venv\\Scripts\\python tests_students/run_all.py [--url URL] [--update]

Per run:  PASS    = module ok, validator VALID, selection and ECTS equal to expected.json
          DRIFT   = module ok, validator VALID, but the selection or ECTS changed (page or solver changed)
          INVALID = validator says invalid, or the module / validator failed (exit code, error text shown)
--update rewrites expected.json from this run (only after the member has reviewed the DRIFT lines).
Each run fetches the live page (module once, validator once); runs go in parallel. Exit 0 only if all PASS.
Outputs go to data/raw/test_runs/ (git-ignored).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent          # supplementary/tests_students
SUPP = HERE.parent                              # supplementary/
OUT = SUPP / "data" / "raw" / "test_runs"
EXPECTED = HERE / "expected.json"
DEFAULT_URL = "https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html"

# children print Turkish names: force UTF-8 both ways so the reader threads never hit cp1254 bytes
CHILD_ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
SUB = dict(capture_output=True, text=True, encoding="utf-8", errors="replace", env=CHILD_ENV)

# run name -> (profile file, objective order); mirrors the TESTS.md blocks T1..T8 (T7 a-d)
RUNS = {
    "T1": ("T1_profile.json", "ects,prefs,compact"),
    "T2": ("T2_profile.json", "ects,prefs,compact"),
    "T3": ("T3_profile.json", "ects,prefs,compact"),
    "T4": ("T4_profile.json", "ects,prefs,compact"),
    "T5": ("T5_profile.json", "ects,prefs,compact"),
    "T6": ("T6_profile.json", "ects,prefs,compact"),
    "T7a": ("T7_profile.json", "ects,prefs,compact"),
    "T7b": ("T7_profile.json", "prefs,ects,compact"),
    "T7c": ("T7_nogpa_profile.json", "ects,prefs,compact"),
    "T7d": ("T7_nogpa_profile.json", "compact,ects,prefs"),
    "T8": ("T8_profile.json", "ects,prefs,compact"),
}


def one_run(name: str, url: str) -> dict:
    profile, objective = RUNS[name]
    prof_path = HERE / profile
    sel_path = OUT / f"{name}_sel.json"
    py = [sys.executable, "-W", "ignore", "-X", "utf8"]
    mod = subprocess.run(py + ["-m", "module.cli", "--profile", str(prof_path), "--objective", objective,
                               "--url", url, "--json", "--out", str(sel_path)],
                         cwd=SUPP, **SUB)
    res = {"run": name, "module_exit": mod.returncode, "error": mod.stderr.strip()[:200]}
    if mod.returncode != 0:
        return res
    sel = json.loads(sel_path.read_text(encoding="utf-8"))
    res["selection"] = sorted(f"{s['code']}-{s['section']}" for s in sel["selection"])
    res["ects"] = sel["score"].get("ects")
    val = subprocess.run(py + ["validate.py", "--profile", str(prof_path), "--selection", str(sel_path),
                               "--url", url],
                         cwd=SUPP / "validator", **SUB)
    (OUT / f"{name}_val.json").write_text(val.stdout, encoding="utf-8")
    res["validator_exit"] = val.returncode
    try:
        verdict = json.loads(val.stdout)
    except ValueError:
        verdict = {"valid": None, "error": (val.stdout + val.stderr).strip()[:200]}
    res["valid"] = verdict.get("valid")
    res["violations"] = verdict.get("violations") or verdict.get("error") or []
    return res


def status(res: dict, exp: dict | None) -> str:
    if res["module_exit"] != 0 or res.get("valid") is not True:
        return "INVALID"
    if exp is None or exp["selection"] != res["selection"] or exp["ects"] != res["ects"]:
        return "DRIFT"
    return "PASS"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--update", action="store_true", help="rewrite expected.json from this run")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    expected = json.loads(EXPECTED.read_text(encoding="utf-8")) if EXPECTED.exists() else {}

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda n: one_run(n, args.url), RUNS))

    counts = {"PASS": 0, "DRIFT": 0, "INVALID": 0}
    for res in results:
        exp = expected.get(res["run"])
        st = status(res, exp)
        counts[st] += 1
        print(f"{st:7} {res['run']:4} ects={res.get('ects')} valid={res.get('valid')}")
        if st == "INVALID":
            print(f"        module exit {res['module_exit']} {res['error']}  violations: {res.get('violations')}")
        elif st == "DRIFT":
            if exp is None:
                print("        no expected entry")
            else:
                old, new = set(exp["selection"]), set(res["selection"])
                print(f"        ects {exp['ects']} -> {res['ects']}; removed {sorted(old - new)}; "
                      f"added {sorted(new - old)}")
    print(f"{counts['PASS']} PASS, {counts['DRIFT']} DRIFT, {counts['INVALID']} INVALID of {len(results)}")

    if args.update:
        new = {r["run"]: {"selection": r["selection"], "ects": r["ects"]} for r in results if "selection" in r}
        EXPECTED.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"expected.json rewritten ({len(new)} runs)")
    return 0 if counts["PASS"] == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
