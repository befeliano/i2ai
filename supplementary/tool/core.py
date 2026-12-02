"""Core of the student tool: answers -> profile -> selection -> validator verdict -> Turkish text.

No input() and no print() here, so a website can reuse every function (decision 13:38).
Each `parse_*` function takes the raw answer text and returns (value, error); error is a Turkish
message for the student, or None. Uses member A's public API only (module.parser.parse,
module.solver.solve) and member B's validator API (validator/checks.validate, validator/page_reader).
"""
import datetime
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SUPP = os.path.dirname(HERE)
OUT_DIR = os.path.join(HERE, "out")
DEFAULT_URL = "https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html"

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
DAY_TR = {"Mon": "Pzt", "Tue": "Sal", "Wed": "Çar", "Thu": "Per", "Fri": "Cum"}
DAY_ALIASES = {  # folded spelling -> contract day
    "pzt": "Mon", "pts": "Mon", "pt": "Mon", "pazartesi": "Mon",
    "sal": "Tue", "sl": "Tue", "sali": "Tue",
    "car": "Wed", "cr": "Wed", "crs": "Wed", "carsamba": "Wed",
    "per": "Thu", "pr": "Thu", "prs": "Thu", "persembe": "Thu",
    "cum": "Fri", "cu": "Fri", "cuma": "Fri",
}
WHOLE_DAY = ("08:00", "23:59")
YEARS = {"1": 1, "2": 2, "3": 3, "4": 4, "yl": "YL", "dk": "Dk"}
OBJECTIVES = {  # preset number -> (Turkish label, lexicographic order for module.solver.solve)
    "1": ("Önce AKTS (varsayılan)", ("ects", "prefs", "compact")),
    "2": ("Önce tercihlerim", ("prefs", "ects", "compact")),
    "3": ("Önce sıkışık hafta (az gün, az boşluk)", ("compact", "ects", "prefs")),
}
CODE_RE = re.compile(r"^(\d{6,12}|\*@\S+)$")


# ---------------------------------------------------------------- text helpers
def fold(text):
    """Case- and accent-insensitive Turkish key: 'Çarşamba' -> 'carsamba', 'İ' -> 'i'."""
    text = unicodedata.normalize("NFD", str(text or "")).replace("ı", "i").replace("I", "i")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.casefold().split())


def join_errors(errs):
    """Several problems in one answer -> one message, one problem per line."""
    return "\n".join(errs) if errs else None


def split_list(text):
    return [t for t in re.split(r"[,;\s]+", text or "") if t]


def hhmm(minutes):
    return "%02d:%02d" % (minutes // 60, minutes % 60)


def _time(text):
    """'9' -> '09:00', '13:30' / '13.30' -> '13:30'; None if not a valid time."""
    m = re.fullmatch(r"(\d{1,2})(?:[:.](\d{2}))?", text.strip())
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if h > 23 or mi > 59:
        return None
    return "%02d:%02d" % (h, mi)


# ---------------------------------------------------------------- page
def load_timetable(url=DEFAULT_URL):
    """Live page -> timetable dict (contract section 1). Raises on network/page errors."""
    if SUPP not in sys.path:
        sys.path.insert(0, SUPP)
    from module import parser
    return parser.parse(url)


def course_index(tt):
    """code or id -> course; code '*' is ambiguous (two courses), so only '*@<year>' ids are keys."""
    idx = {}
    for c in tt.get("courses", []):
        idx[c["id"]] = c
        if c["code"] != "*":
            idx[c["code"]] = c
    return idx


def instructors(tt):
    names = set()
    for c in tt.get("courses", []):
        for s in c.get("sections", []):
            names.update(s.get("instructors") or [])
            names.update(s.get("rotation_with") or [])
    return sorted(n for n in names if n and fold(n) != "tbd")


def groups(tt):
    """Numbered elective groups: [(number, page name, codes offered on this page)]."""
    on_page = {c["code"] for c in tt.get("courses", [])}
    out = []
    for i, (name, members) in enumerate(sorted(tt.get("elective_group_members", {}).items()), 1):
        out.append((i, name, sorted(set(members) & on_page)))
    return out


def course_list(tt):
    """Lines for the '?' help: courses by page column."""
    cols = {}
    for c in tt.get("courses", []):
        cols.setdefault(str(c.get("year")), []).append(c)
    lines = []
    for col in ("1", "2", "3", "4", "YL", "Dk"):
        if col in cols:
            lines.append("%s:" % ({"YL": "Yüksek lisans", "Dk": "Doktora"}.get(col, col + ". sınıf")))
            for c in sorted(cols[col], key=lambda x: x["id"]):
                lines.append("  %-11s %s" % (c["id"], c.get("name", "")))
    return lines


# ---------------------------------------------------------------- answer parsers: (value, error)
def parse_year(text):
    key = fold(text)
    if key in YEARS:
        return YEARS[key], None
    return None, "Sınıf 1, 2, 3, 4, YL veya Dk olmalı."


def parse_curriculum_2021(text):
    key = fold(text)
    if key in ("", "h", "hayir", "n", "no"):
        return "2024", None
    if key in ("e", "evet", "y", "yes"):
        return "2021", None
    return None, "Lütfen 'e' (evet) ya da 'h' (hayır) yazın; Enter = hayır (2024)."


def parse_gpa(text):
    t = (text or "").strip().replace(",", ".")
    if not t:
        return None, None
    try:
        v = float(t)
    except ValueError:
        return None, "Not ortalaması 0.00 ile 4.00 arasında bir sayı olmalı (örn. 2.85), boşsa Enter."
    if not 0.0 <= v <= 4.0:
        return None, "Not ortalaması 0.00 ile 4.00 arasında olmalı."
    return v, None


def parse_codes(text, tt, allow_off_page=False):
    """Course codes separated by commas/spaces. Returns (codes, error) or, with allow_off_page,
    (codes on the page, None) and the dropped ones are reported by `off_page_codes`."""
    idx = course_index(tt)
    codes, bad, star, form = [], [], [], []
    for tok in split_list(text):
        if tok == "*":
            star.append(tok)
        elif not CODE_RE.match(tok):
            form.append(tok)
        elif tok in idx:
            code = idx[tok]["id"] if tok.startswith("*") else tok
            if code not in codes:
                codes.append(code)
        else:
            bad.append(tok)
    errs = []   # every problem in the answer at once (drill B4), not one per attempt
    if form:
        errs.append("Ders kodu rakamlardan oluşur (örn. 152112017): %s" % ", ".join(form))
    if star:
        stars = ", ".join(c["id"] for c in tt.get("courses", []) if c["code"] == "*")
        errs.append("'*' kodu iki farklı derse ait; hangisi olduğunu yazın: %s" % stars)
    if bad and not allow_off_page:
        errs.append("Bu dönem sayfada olmayan kod: %s ('?' yazarsanız listeyi görürsünüz)" % ", ".join(bad))
    if errs:
        return None, join_errors(errs)
    return codes, None


def off_page_codes(text, tt):
    idx = course_index(tt)
    return [t for t in split_list(text) if CODE_RE.match(t) and t not in idx]


def parse_busy(text):
    """'Cum 13-18, Pzt 9-12, Sal' -> [{"day": "Fri", "start": "13:00", "end": "18:00"}, ...]."""
    slots, errs = [], []
    for part in [p.strip() for p in re.split(r"[,;]+", text or "") if p.strip()]:
        m = re.fullmatch(r"(\S+)(?:\s+(\S+)\s*-\s*(\S+))?", part.replace("–", "-"))
        if not m or fold(m.group(1)) not in DAY_ALIASES:
            errs.append("'%s' anlaşılmadı. Örnek: Cum 13-18, Pzt 9-12 (gün tek başına = bütün gün)" % part)
            continue
        day = DAY_ALIASES[fold(m.group(1))]
        if m.group(2):
            start, end = _time(m.group(2)), _time(m.group(3))
            if not start or not end:
                errs.append("'%s': saat 9, 13 veya 13:30 gibi yazılmalı." % part)
                continue
            if start >= end:
                errs.append("'%s': başlangıç bitişten önce olmalı." % part)
                continue
        else:
            start, end = WHOLE_DAY
        slots.append({"day": day, "start": start, "end": end})
    if errs:
        return None, join_errors(errs)
    return slots, None


def parse_instructors(text, tt):
    names = [n.strip() for n in re.split(r"[,;]+", text or "") if n.strip()]
    known = [fold(n) for n in instructors(tt)]
    missing = [n for n in names if not any(fold(n) in k for k in known)]
    if missing:
        return None, ("Sayfada bu isimle hoca yok: %s (isimden bir parça da yazabilirsiniz)"
                      % ", ".join(missing))
    return names, None


def parse_electives(text, tt):
    """'1=1, 4=2' (group number = how many courses) -> {page group name: count}."""
    table = {str(n): name for n, name, _ in groups(tt)}
    out, errs = {}, []
    for part in split_list((text or "").replace(" =", "=").replace("= ", "=")):
        m = re.fullmatch(r"(\d+)(?:=|:|x)(\d+)", part)
        if not m:
            errs.append("'%s' anlaşılmadı. Örnek: 1=1, 4=2 (grup numarası = ders sayısı)" % part)
        elif m.group(1) not in table:
            errs.append("Grup numarası %s yok; 1 ile %d arası olmalı." % (m.group(1), len(table)))
        else:
            out[table[m.group(1)]] = out.get(table[m.group(1)], 0) + int(m.group(2))
    if errs:
        return None, join_errors(errs)
    return {k: v for k, v in out.items() if v > 0}, None


def parse_yes(text, default=True):
    """'e'/'h' answer; Enter = default."""
    key = fold(text)
    if key == "":
        return default, None
    if key in ("e", "evet", "y", "yes"):
        return True, None
    if key in ("h", "hayir", "n", "no"):
        return False, None
    return None, "Lütfen 'e' (evet) ya da 'h' (hayır) yazın."


def parse_objective(text):
    key = (text or "").strip() or "1"
    if key in OBJECTIVES:
        return key, None
    return None, "1, 2 veya 3 yazın (Enter = 1)."


# ---------------------------------------------------------------- profile
def build_profile(year, curriculum="2024", gpa=None, retakes=(), passed=(), busy=(), avoid_instructors=(),
                  want_courses=(), electives=None):
    """Contract v1.2 profile (section 2). Wanted graduate/'*' courses are also put in extra_courses
    (decision Q5: such courses are selectable by undergraduates only when named there)."""
    return {"year": year, "curriculum": curriculum, "gpa": gpa, "retakes": list(retakes),
            "exclude": list(passed), "unavailable": list(busy), "avoid_courses": [],
            "avoid_instructors": list(avoid_instructors), "want_courses": list(want_courses),
            "want_instructors": [], "electives": dict(electives or {}), "extra_courses": []}


def check_profile(p, tt):
    """Errors (Turkish) in a profile loaded from a file; empty list = usable."""
    errs = []
    if fold(p.get("year")) not in YEARS:
        errs.append("year: 1, 2, 3, 4, YL veya Dk olmalı")
    if str(p.get("curriculum", "2024")) not in ("2024", "2021"):
        errs.append("curriculum: 2024 veya 2021 olmalı")
    if p.get("gpa") is not None and parse_gpa(str(p["gpa"]))[1]:
        errs.append("gpa: 0.00-4.00 olmalı")
    idx = course_index(tt)
    for field in ("retakes", "want_courses", "extra_courses"):
        bad = [c for c in p.get(field) or [] if c not in idx]
        if bad:
            errs.append("%s: sayfada olmayan kod %s" % (field, ", ".join(bad)))
    for i, u in enumerate(p.get("unavailable") or []):
        if u.get("day") not in DAYS or not _time(u.get("start", "")) or not _time(u.get("end", "")):
            errs.append("unavailable[%d]: gün Mon..Fri, saat HH:MM olmalı" % i)
    names = {fold(n): n for _, n, _ in groups(tt)}
    for g in (p.get("electives") or {}):
        if fold(g) not in names:
            errs.append("electives: sayfada '%s' grubu yok" % g)
    return errs


def canonical_profile(p, tt):
    """Fill defaults, use the page's spelling of group names, year '1' -> 1."""
    q = build_profile(YEARS[fold(p["year"])], str(p.get("curriculum", "2024")), p.get("gpa"))
    for k in ("retakes", "exclude", "unavailable", "avoid_courses", "avoid_instructors", "want_courses",
              "want_instructors", "extra_courses"):
        q[k] = list(p.get(k) or [])
    names = {fold(n): n for _, n, _ in groups(tt)}
    q["electives"] = {names[fold(g)]: int(n) for g, n in (p.get("electives") or {}).items() if int(n) > 0}
    return q


def add_extra_for_wanted(p, tt):
    """Wanted graduate or '*' courses go to extra_courses too (decision Q5)."""
    idx = course_index(tt)
    for code in p["want_courses"]:
        c = idx.get(code)
        if c and (c["code"] == "*" or str(c.get("year")) in ("YL", "Dk")) and code not in p["extra_courses"]:
            p["extra_courses"].append(code)
    return p


# ---------------------------------------------------------------- solve + verify
def solve(tt, profile, preset="1", scenarios=1):
    """scenarios > 1: the result also has "scenarios" (up to that many ranked selections, best first)."""
    if SUPP not in sys.path:
        sys.path.insert(0, SUPP)
    from module import solver
    if scenarios > 1:
        return solver.solve(tt, profile, objective=OBJECTIVES[preset][1], scenarios=scenarios)
    return solver.solve(tt, profile, objective=OBJECTIVES[preset][1])


def check_meetings(url=DEFAULT_URL):
    """The validator's own reading of the live page, to verify several selections with one fetch."""
    if SUPP not in sys.path:
        sys.path.insert(0, SUPP)
    from validator import load_meetings
    return load_meetings(url)


def verify(result, profile, url=DEFAULT_URL, meetings=None):
    """Independent check: the validator re-reads the live page itself (validator.validate_selection),
    or uses `meetings` from check_meetings (also the validator's own page reading)."""
    if SUPP not in sys.path:
        sys.path.insert(0, SUPP)
    from validator import validate_selection
    if meetings is not None:
        return validate_selection(result, profile, url=url, meetings=meetings)
    return validate_selection(result, profile, url=url)


NO_COMPULSORY_WARNING = "Bu dönem zorunlu dersiniz yok; seçmeli seçin."


def no_compulsory_hint(result, profile):
    """Drill B3: True when the student got no compulsory course this term (none placed and none left
    unplaced, e.g. a 4th-year student) and chose no electives and no wanted courses, so the result is
    valid but empty of required work. Unplaced retakes do not count as compulsory. A student who gave
    want_courses or electives already chose (M40), so no hint then."""
    if not result.get("feasible") or profile.get("electives") or profile.get("want_courses"):
        return False
    if any(s.get("kind") in ("compulsory", "elective") for s in result.get("selection", [])):
        return False
    own = set(profile.get("retakes") or []) | set(profile.get("want_courses") or [])
    return all(n.get("code") in own for n in result.get("not_placed") or [])


def group_lines(tt):
    """Lines listing the page's elective groups with their offered codes (numbered as in the question)."""
    return ["  %d) %-24s %s" % (n, name, ", ".join(codes) or "-") for n, name, codes in groups(tt)]


# ---------------------------------------------------------------- Turkish report
def render(result, profile, report, preset="1"):
    out = []
    gpa = profile.get("gpa")
    score = result.get("score") or {}
    cap = result.get("load_cap") or score.get("load_cap")
    out.append("Öğrenci : %s. sınıf, müfredat %s, not ortalaması %s | hedef: %s" % (
        profile["year"], profile["curriculum"], "-" if gpa is None else "%.2f" % gpa, OBJECTIVES[preset][0]))
    if not result.get("feasible"):
        out.append("")
        out.append("Geçerli bir seçim bulunamadı: %s" % result.get("reason", "bilinmeyen neden"))
    sel = result.get("selection", [])
    out.append("")
    out.append("Seçilen dersler (%d)" % len(sel))
    out.append("  %-11s %-5s %4s  %s" % ("Kod", "Şube", "AKTS", "Ders"))
    kinds = {"retake": " [alttan]", "elective": " [seçmeli]", "optional": " [istediğim]"}
    for s in sel:
        out.append("  %-11s %-5s %4s  %s%s" % (s["code"], s["section"], "-" if s.get("ects") is None else s["ects"],
                                              s.get("name", ""), kinds.get(s.get("kind"), "")))
    if sel:
        out.append("  AKTS toplamı %s, yük %s / üst sınır %s" % (score.get("ects"), score.get("load"), cap))
        out.append("")
        out.extend(week_table(sel))
    if result.get("not_placed"):
        out.append("")
        out.append("Yerleştirilemeyenler (%d)  [neden metni çözücüden, İngilizce]" % len(result["not_placed"]))
        for n in result["not_placed"]:
            out.append("  %-11s %s" % (n.get("code"), n.get("reason", "")))
    if result.get("notes"):
        out.append("")
        out.append("Notlar")
        out.extend("  " + str(n) for n in result["notes"])
    out.append("")
    if report is None:
        out.append("Doğrulama yapılamadı.")
    elif report["valid"]:
        out.append("Doğrulandı (bağımsız doğrulayıcı sayfayı yeniden okudu; %s)" % "; ".join(report["notes"]))
    else:
        out.append("DOĞRULANMADI — ihlaller:")
        out.extend("  %s: %s" % (v["check"], v["detail"]) for v in report["violations"])
    return "\n".join(out)


def week_table(sel, width=12):
    """Hour-by-day grid; a cell shows code-section of the meeting running in that hour."""
    cells, hours = {}, set()
    for s in sel:
        for m in s.get("meetings", []):
            for h in range(m["start"] // 60, (m["end"] + 59) // 60):
                cells.setdefault((m["day"], h), []).append("%s-%s" % (s["code"], s["section"]))
                hours.add(h)
    if not hours:
        return []
    lines = ["Haftalık program", "  Saat  " + "".join(DAY_TR[d].ljust(width) for d in DAYS)]
    for h in range(min(hours), max(hours) + 1):
        row = []
        for d in DAYS:
            txt = "/".join(cells.get((d, h), [])) or "."
            row.append(txt[:width - 1].ljust(width))
        lines.append("  %02d:00 " % h + "".join(row))
    return lines


def save(profile, result, report, out_dir=OUT_DIR):
    """Write profile and selection (+ validator verdict) JSON; return the two paths."""
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    p_path = os.path.join(out_dir, "%s_profil.json" % stamp)
    s_path = os.path.join(out_dir, "%s_secim.json" % stamp)
    doc = dict(result)
    if report is not None:
        doc["validator"] = {"valid": report["valid"], "violations": report["violations"], "notes": report["notes"]}
    for path, data in ((p_path, profile), (s_path, doc)):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    return p_path, s_path
