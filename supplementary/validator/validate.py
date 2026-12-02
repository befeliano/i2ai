"""Independent validator: is this selection valid for this student on the live page?

Function (for the tool and other code), run from supplementary/:
    from validator import validate_selection
    verdict = validate_selection(selection_doc, profile)            # fetches the live page
    verdict = validate_selection(selection_doc, profile, meetings=m) # reuse meetings already read
CLI:
    python validate.py --profile student.json --selection selection.json [--url URL] [--html FILE]

Inputs follow supplementary/contracts/CONTRACT.md (profile = section 2, selection = section 3; only
selection[].code and .section are read). The page is fetched live unless meetings or an html file is given.
Verdict dict: {"valid": bool, "violations": [{"check", "detail"}], "notes": [...], "meetings": [...],
"source": str}. CLI exit code: 0 valid, 1 invalid, 2 input or page error (one line "error: ..." on stderr).
"""
from __future__ import annotations

import argparse
import json
import sys

try:  # package import (validator.validate) or flat import (inside validator/)
    from . import page_reader
    from .checks import validate
except ImportError:
    import page_reader
    from checks import validate


def selection_keys(selection_doc: dict) -> list[str]:
    return [f"{item['code']}-{item['section']}" for item in selection_doc.get("selection", [])]


def load_meetings(url: str = page_reader.PAGE_URL, html_file: str | None = None) -> list[dict]:
    """Read the page once (live by default) so a caller can validate many selections against it."""
    return page_reader.load(url=url, html_file=html_file)


def validate_selection(selection_doc: dict, profile: dict, url: str = page_reader.PAGE_URL,
                       meetings: list[dict] | None = None, html_file: str | None = None) -> dict:
    """Judge one selection for one student. Pure apart from the page fetch; never raises on an invalid
    selection (that is a verdict). Raises OSError / ValueError if the page cannot be read or parsed."""
    if meetings is None:
        meetings = load_meetings(url, html_file)
        source = html_file or url
    else:
        source = "meetings given by caller"
    verdict = validate(selection_keys(selection_doc), profile, meetings)
    verdict["source"] = source
    return verdict


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate a course selection against the live timetable page.")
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
        verdict = validate_selection(sel_doc, profile, url=args.url, html_file=args.html)
    except (OSError, ValueError, KeyError) as e:  # page_reader.PageReadError is a ValueError
        msg = e.args[0] if isinstance(e, KeyError) and e.args else str(e)
        print(f"error: {msg}", file=sys.stderr)
        print(json.dumps({"valid": None, "error": str(msg)}))
        return 2
    print(json.dumps(verdict, ensure_ascii=False, indent=2))
    return 0 if verdict["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
