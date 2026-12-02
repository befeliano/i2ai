"""Submission packager: pre-checks, then pair10_teamCluster.zip from git-tracked files.

Run from the repo root (stdlib only):
    python supplementary/tools/make_zip.py              # dry run (default): checks + file list, no zip
    python supplementary/tools/make_zip.py --dry-run    # same, explicit
    python supplementary/tools/make_zip.py --build      # checks, then writes the zip (refused on any FAIL)
Exit code: 0 all checks ok, 1 a check failed, 2 not a git repo / git missing.

Pre-checks (each prints ok / FAIL):
  1. Line limits: REPORT.md 250, TESTS.md 150, DECISIONS.md 100 lines; every line max 120 characters.
  2. REPORT.md line 1 is "# pair10_teamCluster"; its "## " headings are exactly the 14 sections, in order.
  3. No image files (png jpg jpeg gif svg webp bmp) and no Markdown/HTML image tags in the files to pack.
  4. No email address in any packed file, and none of the words in supplementary/tools/private_words.txt
     (optional, git-ignored, one word per line, case-insensitive; members fill it with names / numbers).
Rules may change in Part 2: the constants below are the only place to edit.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ZIP_NAME = "pair10_teamCluster.zip"
TOP_FOLDER = "pair10_teamCluster"
REPORT_TITLE = "# pair10_teamCluster"
LINE_LIMITS = {"REPORT.md": 250, "TESTS.md": 150, "DECISIONS.md": 100}
MAX_CHARS = 120
SECTIONS = ["AI use", "Problem design", "Questions your design answers", "Project structure", "Functions",
            "Input", "Objective", "When the objective changes", "Data", "How to run it", "Checks", "Sources",
            "After the class", "Other topics"]
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"}
EXCLUDE_DIRS = {".venv", "venv", "__pycache__", ".git"}            # any path component
EXCLUDE_PREFIXES = ("supplementary/data/raw/", "supplementary/tool/out/",
                    "supplementary/web/static/assets/")   # logo: in the repo, never in the zip (no images)
EXCLUDE_EXT = {".zip", ".pdf"}
PRIVATE_WORDS = Path("supplementary/tools/private_words.txt")

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
IMG_TAG_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)|<img\b", re.IGNORECASE)


class Report:
    def __init__(self) -> None:
        self.failed = 0

    def ok(self, msg: str, details: list[str] | None = None) -> None:  # same signature as fail()
        print(f"ok   {msg}")

    def fail(self, msg: str, details: list[str] | None = None, limit: int = 20) -> None:
        self.failed += 1
        print(f"FAIL {msg}")
        for d in (details or [])[:limit]:
            print(f"       {d}")
        if details and len(details) > limit:
            print(f"       ... {len(details) - limit} more")


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def excluded(path: str) -> bool:
    parts = path.split("/")
    return (any(p in EXCLUDE_DIRS for p in parts) or path.startswith(EXCLUDE_PREFIXES)
            or Path(path).suffix.lower() in EXCLUDE_EXT or path == PRIVATE_WORDS.as_posix())


def read_text(path: str) -> str | None:
    """File text, or None for a binary file."""
    try:
        return Path(path).read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


def check_line_limits(r: Report) -> None:
    for name, max_lines in LINE_LIMITS.items():
        text = read_text(name) if Path(name).is_file() else None
        if text is None:
            r.fail(f"{name}: missing or not UTF-8 text")
            continue
        lines = text.splitlines()
        (r.ok if len(lines) <= max_lines else r.fail)(f"{name}: {len(lines)}/{max_lines} lines")
        long = [f"line {i}: {len(l)} chars" for i, l in enumerate(lines, 1) if len(l) > MAX_CHARS]
        if long:
            r.fail(f"{name}: {len(long)} line(s) over {MAX_CHARS} characters", long)
        else:
            r.ok(f"{name}: every line <= {MAX_CHARS} characters")


def check_report_structure(r: Report) -> None:
    text = read_text("REPORT.md") if Path("REPORT.md").is_file() else None
    if text is None:
        r.fail("REPORT.md: missing")
        return
    lines = text.splitlines()
    first = lines[0] if lines else ""
    (r.ok if first == REPORT_TITLE else r.fail)(f"REPORT.md line 1 is '{first}' (want '{REPORT_TITLE}')")
    found = [l[3:].strip() for l in lines if l.startswith("## ")]
    if found == SECTIONS:
        r.ok(f"REPORT.md: the {len(SECTIONS)} '## ' sections, exact names, in order")
        return
    diff = []
    for i in range(max(len(found), len(SECTIONS))):
        want = SECTIONS[i] if i < len(SECTIONS) else "(none)"
        got = found[i] if i < len(found) else "(none)"
        if want != got:
            diff.append(f"heading {i + 1}: got '{got}', want '{want}'")
    r.fail(f"REPORT.md: '## ' headings differ ({len(found)} found, {len(SECTIONS)} wanted)", diff)


def check_images(r: Report, files: list[str], texts: dict[str, str]) -> None:
    images = [f for f in files if Path(f).suffix.lower() in IMAGE_EXT]
    tags = [f"{f}:{i}" for f, t in texts.items() if f.endswith((".md", ".html", ".htm"))
            for i, l in enumerate(t.splitlines(), 1) if IMG_TAG_RE.search(l)]
    (r.fail if images else r.ok)("image files in the package: " + (", ".join(images) or "none"), images)
    (r.fail if tags else r.ok)("image tags in Markdown/HTML: " + ("found" if tags else "none"), tags)


def load_private_words(r: Report, tracked: list[str]) -> list[str]:
    if PRIVATE_WORDS.as_posix() in tracked:
        r.fail(f"{PRIVATE_WORDS.as_posix()} is tracked by git: it must stay git-ignored (it lists private words)")
    if not PRIVATE_WORDS.is_file():
        print(f"note {PRIVATE_WORDS.as_posix()} not found: only the email check runs (members should create it)")
        return []
    words = [w.strip() for w in PRIVATE_WORDS.read_text(encoding="utf-8").splitlines()]
    words = [w for w in words if w and not w.startswith("#")]
    print(f"note {len(words)} private word(s) loaded (not printed)")
    return words


def check_identity(r: Report, texts: dict[str, str], words: list[str]) -> None:
    emails = [f"{f}:{i}" for f, t in texts.items() for i, l in enumerate(t.splitlines(), 1) if EMAIL_RE.search(l)]
    (r.fail if emails else r.ok)("email addresses in packed files: " + ("found" if emails else "none"), emails)
    if not words:
        return
    folded = [w.casefold() for w in words]
    hits = []
    for f, t in texts.items():
        for i, l in enumerate(t.splitlines(), 1):
            lc = l.casefold()
            hits += [f"{f}:{i} (word #{k + 1} of private_words.txt)" for k, w in enumerate(folded) if w in lc]
    (r.fail if hits else r.ok)("private words in packed files: " + ("found" if hits else "none"), hits)


def build_zip(files: list[str]) -> None:
    with zipfile.ZipFile(ZIP_NAME, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f"{TOP_FOLDER}/{f}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pre-check and package the submission zip.")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="checks + file list, no zip (default)")
    mode.add_argument("--build", action="store_true", help="write the zip if every check passes")
    args = ap.parse_args(argv)

    if not Path(".git").exists():
        print("run from the repo root (no .git here)")
        return 2
    try:
        tracked = tracked_files()
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"git ls-files failed: {e}")
        return 2

    r = Report()
    missing = [f for f in tracked if not Path(f).is_file()]
    files = sorted(f for f in tracked if not excluded(f) and Path(f).is_file())
    texts = {f: t for f in files if (t := read_text(f)) is not None}

    print("== pre-checks")
    check_line_limits(r)
    check_report_structure(r)
    check_images(r, files, texts)
    check_identity(r, texts, load_private_words(r, tracked))

    print(f"== package: {ZIP_NAME} (folder {TOP_FOLDER}/), {len(files)} files "
          f"({len(tracked) - len(files) - len(missing)} tracked files excluded)")
    if missing:
        print(f"note {len(missing)} tracked file(s) deleted in the working tree, not packed: {', '.join(missing)}")
    for f in files:
        print(f"  {TOP_FOLDER}/{f}")

    if r.failed:
        print(f"== {r.failed} check(s) FAILED: zip not built")
        return 1
    if args.build:
        build_zip(files)
        print(f"== built {ZIP_NAME}")
    else:
        print("== all checks ok; dry run, zip not built (use --build when the rules are final)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
