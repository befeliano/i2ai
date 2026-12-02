"""Timetable parser (contract v1.0, section 1).

Reads the live timetable page and returns a dict: course -> section -> meetings.
Facts come from the course-card data-* attributes (key, day, hour, span, minutes, flags);
all human text (names, instructors, groups, rooms) comes from the visible card / tooltip
strings, normalised to Unicode NFC, because the data-* text is lower-cased with a broken
Turkish dotted i ("i" + U+0307).

Usage (from supplementary/):
    python -m module.parser URL [--out FILE] [--summary]
"""
import argparse
import datetime
import json
import re
import sys
import unicodedata
from collections import Counter, OrderedDict

import requests
from bs4 import BeautifulSoup

SCHEMA_VERSION = "1.3"
DAYS = OrderedDict([("Pazartesi", "Mon"), ("Salı", "Tue"), ("Çarşamba", "Wed"),
                    ("Perşembe", "Thu"), ("Cuma", "Fri")])
TYPES = {"Zorunlu": "compulsory", "Seçmeli": "elective"}
UNDERGRAD_YEARS = ("1", "2", "3", "4")
KEY_RE = re.compile(r"^(?P<code>[^-]+)-(?P<section>[^-]+)(?:-(?P<part>P\d+))?$")
TIME_TEXT_RE = re.compile(r"(\d{1,2})(?::(\d{2}))?\s*-\s*(\d{1,2})(?::(\d{2}))?")


# ---------------------------------------------------------------- text helpers
def nfc(text):
    """NFC + collapsed whitespace; None/empty -> ''."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def fold(text):
    """Comparison key: NFC, Turkish-aware lower case, combining dot removed."""
    t = unicodedata.normalize("NFC", text or "").replace("İ", "i").replace("I", "ı").lower()
    t = unicodedata.normalize("NFD", t).replace("̇", "")
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", t)).strip()


def tr_title(text):
    """Turkish title case: 'TEKNİK SEÇMELİ 1' -> 'Teknik Seçmeli 1'; single letters stay upper."""
    words = []
    for w in nfc(text).split(" "):
        if len(w) <= 1:
            words.append(w.upper())
            continue
        head = w[0].replace("i", "İ").replace("ı", "I").upper()
        words.append(head + fold(w[1:]))
    return " ".join(words)


def to_number(text):
    t = nfc(text).replace(",", ".")
    if not t:
        return None
    try:
        f = float(t)
    except ValueError:
        return None
    return int(f) if f == int(f) else f


# ---------------------------------------------------------------- page pieces
def _js_object(html, name):
    m = re.search(r"\b" + name + r"\s*=\s*(\{.*?\})\s*;", html, re.S)
    if not m:
        return {}
    return json.loads(m.group(1))


def _group_names(html):
    """Return (fold(key) -> readable name, readable name -> member codes)."""
    raw_groups = _js_object(html, "SECMELI_GRUPLARI")
    display = _js_object(html, "SECMELI_DISPLAY")
    names = OrderedDict()
    for key in list(display) + list(raw_groups):
        if fold(key) in names:
            continue
        shown = display.get(key, key)
        shown = shown.split("·", 1)[1] if "·" in shown else shown   # drop "2024 · "
        names[fold(key)] = tr_title(shown)
    members = OrderedDict()
    for key, codes in raw_groups.items():
        members[names[fold(key)]] = [nfc(c) for c in codes]
    return names, members


def _split_groups(data_grup, names):
    """data-grup may hold several group keys joined by spaces; match longest known keys first."""
    rest = fold(data_grup)
    found = []
    for key in sorted(names, key=len, reverse=True):
        pattern = r"(?:^|\s)" + re.escape(key) + r"(?=\s|$)"
        if re.search(pattern, rest):
            found.append((rest.find(key), names[key]))
            rest = re.sub(pattern, " ", rest, count=1)
    leftover = rest.strip()
    if leftover:                       # unknown group: keep it, readable
        found.append((10 ** 6, tr_title(leftover)))
    return [n for _, n in sorted(found)]


def _curricula(card):
    """Tooltip table -> {'2024': {...}, '2021': {...}}, plus T+U hours."""
    blocks = OrderedDict()
    current = None
    theory = practice = None
    for tr in card.select("table.tooltip-table tr"):
        tds = tr.find_all("td")
        if len(tds) == 1 and "tt-sec" in (tds[0].get("class") or []):
            label = nfc(tds[0].get_text())
            year = re.match(r"(\d{4})", label)
            current = OrderedDict([("type", None), ("group", None), ("semester", None),
                                   ("credit", None), ("ects", None)])
            blocks[year.group(1) if year else label] = current
            continue
        if len(tds) != 2:
            continue
        lbl, val = nfc(tds[0].get_text()), nfc(tds[1].get_text())
        if lbl == "T + U":
            parts = [to_number(p) for p in val.split("+")]
            if len(parts) == 2:
                theory, practice = parts
            continue
        if current is None:
            continue
        if lbl == "Grup Türü":
            current["type"] = TYPES.get(val, val)
        elif lbl == "Grup":
            current["group"] = val
        elif lbl == "Yarıyıl":
            current["semester"] = to_number(val)
        elif lbl == "Kredi":
            current["credit"] = to_number(val)
        elif lbl == "ECTS":
            current["ects"] = to_number(val)
    for b in blocks.values():
        b["theory"], b["practice"] = theory, practice
    return blocks


def _grid_rows(soup):
    """grid row -> (day, minute) from the day labels and time labels of the board."""
    day_spans = []
    for d in soup.select("div.day-label"):
        m = re.search(r"grid-row:\s*(\d+)\s*/\s*span\s*(\d+)", d.get("style", ""))
        day = DAYS.get(nfc(d.get("title", "")))
        if m and day:
            day_spans.append((int(m.group(1)), int(m.group(1)) + int(m.group(2)), day))
    rows = {}
    for t in soup.select("div.time-label"):
        m = re.search(r"grid-row:\s*(\d+)", t.get("style", ""))
        hm = re.match(r"(\d{1,2}):(\d{2})", nfc(t.get_text()))
        if not (m and hm):
            continue
        r = int(m.group(1))
        for lo, hi, day in day_spans:
            if lo <= r < hi:
                rows[r] = (day, int(hm.group(1)) * 60 + int(hm.group(2)))
    return rows


def _blocked(soup):
    rows = _grid_rows(soup)
    out = []
    for o in soup.select("div.time-overlay"):
        classes = o.get("class") or []
        kind = next((c.replace("overlay-", "") for c in classes if c.startswith("overlay-")), "other")
        m = re.search(r"grid-row:\s*(\d+)\s*/\s*span\s*(\d+)", o.get("style", ""))
        if not m or int(m.group(1)) not in rows:
            continue
        first, span = int(m.group(1)), int(m.group(2))
        day, start = rows[first]
        end = start + 60 * span
        gctime = TIME_TEXT_RE.search(nfc(o.get("data-gctime", "")))
        if gctime:                     # the overlay's own text wins when present
            start = int(gctime.group(1)) * 60 + int(gctime.group(2) or 0)
            end = int(gctime.group(3)) * 60 + int(gctime.group(4) or 0)
        name = nfc(o.get("data-gcname", "")) or {"lunch": "Lunch", "evening": "Evening"}.get(kind, kind)
        item = OrderedDict([("name", name), ("day", day), ("start", start), ("end", end), ("kind", kind)])
        if o.get("data-gctarget"):
            item["target"] = nfc(o.get("data-gctarget"))
        out.append(item)
    return out


# ---------------------------------------------------------------- cards
def _meeting_time(card):
    a = card.attrs
    hour, span = int(a["data-orig-time"]), int(a["data-span"])
    start, end = hour * 60, (hour + span) * 60
    if a.get("data-min-in") not in (None, ""):
        start = hour * 60 + int(a["data-min-in"])
        end = start + int(a["data-min-len"]) if a.get("data-min-len") not in (None, "") else end
    elif a.get("data-min-len") not in (None, ""):
        end = start + int(a["data-min-len"])
    # cross-check with the time printed on the card face
    shown = card.select_one(".c-time")
    m = TIME_TEXT_RE.search(nfc(shown.get_text(" ")) if shown else "")
    if m:
        s2 = int(m.group(1)) * 60 + int(m.group(2) or 0)
        e2 = int(m.group(3)) * 60 + int(m.group(4) or 0)
        if (s2, e2) != (start, end):
            sys.stderr.write("warning: %s attrs %d-%d vs card text %d-%d\n"
                             % (a.get("data-key"), start, end, s2, e2))
    return start, end


def parse_html(html, source_url=""):
    soup = BeautifulSoup(html, "html.parser")
    group_names, group_members = _group_names(html)
    cards = soup.select("div.course-card")
    if not cards:
        raise ValueError("no course cards found on the page")
    parts = {}        # (course id, section) -> set of Pn parts seen (A4 check)

    # visible instructor names, keyed by folded lower-case form (for data-rotation-with)
    visible_inst = {}
    for c in cards:
        node = c.select_one(".c-inst")
        if node and fold(c.get("data-hoca", "")) != "tbd":
            visible_inst[fold(c.get("data-hoca", ""))] = nfc(node.get_text())

    courses = OrderedDict()
    for c in cards:
        a = c.attrs
        m = KEY_RE.match(nfc(a["data-key"]))
        if not m:
            raise ValueError("unexpected data-key %r" % a["data-key"])
        code, sec = m.group("code"), m.group("section")
        year = nfc(a.get("data-sinif", ""))
        cid = "%s@%s" % (code, year) if code == "*" else code
        parts.setdefault((cid, sec), set())
        if m.group("part"):
            parts[(cid, sec)].add(m.group("part"))
        name_node = c.select_one(".c-name-txt")
        course = courses.get(cid)
        if course is None:
            course = OrderedDict([
                ("id", cid), ("code", code),
                ("name", nfc(name_node.get_text()) if name_node else ""),
                ("year", year), ("curricula", _curricula(c)),
                ("elective_groups", _split_groups(a.get("data-grup", ""), group_names)),
                ("sections", OrderedDict()),
            ])
            courses[cid] = course
        else:
            for g in _split_groups(a.get("data-grup", ""), group_names):
                if g not in course["elective_groups"]:
                    course["elective_groups"].append(g)

        section = course["sections"].get(sec)
        if section is None:
            section = OrderedDict([("section", sec), ("instructors", []), ("instructor_external", False),
                                   ("instructor_tbd", False), ("rotation_with", []), ("meetings", [])])
            course["sections"][sec] = section

        hoca = fold(a.get("data-hoca", ""))
        inst_node = c.select_one(".c-inst")
        if hoca == "tbd" or not hoca:
            section["instructor_tbd"] = True
        else:
            name = nfc(inst_node.get_text()) if inst_node else visible_inst.get(hoca, hoca)
            if name not in section["instructors"]:
                section["instructors"].append(name)
        if a.get("data-hoca-ext") == "1":
            section["instructor_external"] = True
        rot = fold(a.get("data-rotation-with", ""))
        if rot:
            for key in sorted(visible_inst, key=len, reverse=True):
                if key in rot:
                    rot = rot.replace(key, " ")
                    other = visible_inst[key]
                    if key != hoca and other not in section["rotation_with"]:
                        section["rotation_with"].append(other)
            if rot.strip():
                section["rotation_with"].append(nfc(rot))

        day = DAYS.get(nfc(a.get("data-orig-day", "")))
        if day is None:
            raise ValueError("unknown day %r on %s" % (a.get("data-orig-day"), a["data-key"]))
        start, end = _meeting_time(c)
        room_node = c.select_one(".c-room")
        room = nfc(room_node.get_text()) if room_node else ""
        section["meetings"].append(OrderedDict([("key", nfc(a["data-key"])), ("day", day),
                                                ("start", start), ("end", end), ("room", room or None)]))

    day_order = list(DAYS.values())
    out_courses = []
    for course in courses.values():
        secs = []
        for s in course["sections"].values():
            s["meetings"].sort(key=lambda mt: (day_order.index(mt["day"]), mt["start"]))
            secs.append(s)
        course["sections"] = secs
        out_courses.append(course)

    warnings = []
    for course in out_courses:     # A1: undergraduate course without tooltip data (only `*` is legit)
        if course["year"] in UNDERGRAD_YEARS and course["code"] != "*" and not course["curricula"]:
            warnings.append("%s (year %s): no curriculum data on the page (tooltip missing); "
                            "it cannot count as compulsory" % (course["code"], course["year"]))
    for course in out_courses:     # A4: sections of one course with different P-part sets
        sets = dict((s["section"], parts.get((course["id"], s["section"]), set())) for s in course["sections"])
        if len({frozenset(v) for v in sets.values()}) > 1:
            warnings.append("%s: sections have different split parts (%s)" % (course["code"], "; ".join(
                "%s: %s" % (k, "+".join(sorted(v)) or "none") for k, v in sorted(sets.items()))))
        for sec, got in sorted(sets.items()):   # A4b: a split section needs P1..Pn, n >= 2
            n = len(got)
            if got and (n < 2 or got != {"P%d" % i for i in range(1, n + 1)}):
                warnings.append("%s-%s: split parts not P1..Pn in sequence (%s)"
                                % (course["code"], sec, "+".join(sorted(got))))

    return OrderedDict([
        ("schema_version", SCHEMA_VERSION),
        ("source_url", source_url),
        ("fetched_at", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")),
        ("courses", out_courses),
        ("elective_group_members", group_members),
        ("blocked", _blocked(soup)),
        ("warnings", warnings),
    ])


def fetch(url, timeout=30):
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": "timetable-parser/1.0"})
    resp.raise_for_status()
    resp.encoding = "utf-8"
    return resp.text


def parse(url):
    """Fetch the live page and return the contract timetable dict (SCHEMA_VERSION)."""
    return parse_html(fetch(url), source_url=url)


# ---------------------------------------------------------------- summary / CLI
def summary(tt):
    meetings = [(c, s, m) for c in tt["courses"] for s in c["sections"] for m in s["meetings"]]
    lines = []
    lines.append("courses (ids): %d   distinct codes: %d   sections: %d   meetings: %d" % (
        len(tt["courses"]), len({c["code"] for c in tt["courses"]}),
        sum(len(c["sections"]) for c in tt["courses"]), len(meetings)))
    per_year_c = Counter(c["year"] for c in tt["courses"])
    per_year_m = Counter(c["year"] for c, _, _ in meetings)
    order = ["1", "2", "3", "4", "YL", "Dk"]
    years = order + sorted(y for y in per_year_c if y not in order)
    lines.append("per year (courses/meetings): " + ", ".join(
        "%s %d/%d" % (y, per_year_c[y], per_year_m[y]) for y in years if per_year_c[y]))
    lines.append("per day (meetings): " + ", ".join(
        "%s %d" % (d, n) for d, n in sorted(Counter(m["day"] for _, _, m in meetings).items(),
                                            key=lambda kv: list(DAYS.values()).index(kv[0]))))
    elect = [c for c in tt["courses"] if c["elective_groups"]]
    lines.append("courses with elective_groups: %d; groups: %s" % (
        len(elect), ", ".join("%s (%d listed)" % (g, len(v)) for g, v in tt["elective_group_members"].items())))
    tbd = sum(1 for c, s, m in meetings if s["instructor_tbd"])
    ext = sum(1 for c, s, m in meetings if s["instructor_external"])
    rot = sum(1 for c, s, m in meetings if s["rotation_with"])
    noroom = sum(1 for _, _, m in meetings if not m["room"])
    lines.append("meetings: tbd %d, external %d, rotation %d, no room %d" % (tbd, ext, rot, noroom))
    tmpl = Counter(k for c in tt["courses"] for k in c["curricula"])
    lines.append("courses per curriculum: " + ", ".join("%s %d" % kv for kv in sorted(tmpl.items())))
    odd = [m["key"] for _, _, m in meetings if m["start"] % 60 or m["end"] % 60]
    lines.append("non-whole-hour meetings: %s" % (", ".join(odd) or "none"))
    lines.append("blocked: %d (%s)" % (len(tt["blocked"]), ", ".join(
        "%s=%d" % kv for kv in sorted(Counter(b["kind"] for b in tt["blocked"]).items()))))
    lines.append("warnings: %d" % len(tt.get("warnings", [])))
    lines.extend("  " + w for w in tt.get("warnings", []))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Parse the timetable page into contract JSON.")
    ap.add_argument("url")
    ap.add_argument("--out", help="write JSON here instead of stdout")
    ap.add_argument("--summary", action="store_true", help="print counts instead of the JSON")
    args = ap.parse_args(argv)
    tt = parse(args.url)
    for w in tt["warnings"]:
        print("warning: " + w, file=sys.stderr)
    text = json.dumps(tt, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    if args.summary:
        print(summary(tt))
    elif not args.out:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
