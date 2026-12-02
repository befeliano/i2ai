"""Independent validator CLI: is this selection valid for this student on the live page?

  python validate.py --profile student.json --selection selection.json [--url URL] [--html FILE]

Files follow supplementary/contracts/CONTRACT.md v1.0 (profile = section 2, selection = section 3; only
selection[].code and .section are read). The page is fetched live unless --html is given (tests only).
Prints a JSON report. Exit code: 0 valid, 1 invalid, 2 input or page error.
"""
from __future__ import annotations

import argparse
import json
import sys

import page_reader
from checks import validate


def selection_keys(sel_doc: dict) -> list[str]:
    return [f"{item['code']}-{item['section']}" for item in sel_doc.get("selection", [])]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--profile", required=True)
    ap.add_argument("--selection", required=True)
    ap.add_argument("--url", default=page_reader.PAGE_URL)
    ap.add_argument("--html", help="offline scratch copy of the page (tests only)")
    args = ap.parse_args(argv)
    try:
        with open(args.profile, encoding="utf-8") as f:
            profile = json.load(f)
        with open(args.selection, encoding="utf-8") as f:
            sel_doc = json.load(f)
        meetings = page_reader.load(url=args.url, html_file=args.html)
    except (OSError, ValueError, KeyError) as e:
        print(json.dumps({"valid": None, "error": str(e)}))
        return 2
    report = validate(selection_keys(sel_doc), profile, meetings)
    report["source"] = args.html or args.url
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
