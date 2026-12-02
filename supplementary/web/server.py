"""Local web server for the course picker (contract: web/API.md v1.2). Stdlib only.

Run from supplementary/:
    python -m web.server [--port 8000] [--url LINK]
Serves web/static/ at / and the JSON API (/api/meta, /api/solve, /api/reload) on 127.0.0.1 only.
The page is fetched live at start and on POST /api/reload (optionally {"url": ...}: another timetable page
becomes the current one for meta, solve and the validator); every solve is checked by the validator
(tool.core.verify; the validator reads the page itself, once per solve, and judges the best selection and
every scenario). All logic is reused from tool/core.py.
"""
import argparse
import json
import os
import sys
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from tool import core

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".json": "application/json; charset=utf-8", ".png": "image/png",
    ".txt": "text/plain; charset=utf-8", ".ico": "image/x-icon",
}
YEAR_COLUMNS = ("1", "2", "3", "4", "YL", "Dk")
OBJECTIVE_LABELS = {"1": "Önce AKTS", "2": "Önce tercihler", "3": "Önce sıkışık hafta"}
MAX_BODY = 1_000_000
DEFAULT_SCENARIOS, MAX_SCENARIOS = 3, 5


class ApiError(Exception):
    """An error with an HTTP status and a Turkish message for the client."""

    def __init__(self, status, message, details=None):
        super().__init__(message)
        self.status, self.message, self.details = status, message, list(details or [])


class State:
    """The timetable loaded from the live page, shared by all request threads."""

    def __init__(self, url):
        self.url = url
        self.tt = None
        self.load_error = None
        self.lock = threading.Lock()

    def reload(self, url=None):
        """Fetch and parse `url` (default: the current one). Only on success does it become the current
        timetable and url; on any failure the previous timetable stays in use."""
        with self.lock:
            url = url or self.url
        try:
            tt = core.load_timetable(url)
        except Exception as exc:  # network, HTTP status, or page layout
            detail = "%s: %s" % (type(exc).__name__, exc)
            log("sayfa okunamadı (%s): %s" % (url, detail))
            self._failed(detail)
            if isinstance(exc, (OSError, ConnectionError)):   # requests' errors are OSError subclasses
                raise ApiError(503, "Ders programı sayfasına ulaşılamadı.", [detail]) from exc
            raise ApiError(400, "Bu bağlantıdaki sayfa ders programı olarak okunamadı.", [detail]) from exc
        if not tt.get("courses"):
            self._failed("sayfada ders bulunamadı")
            raise ApiError(400, "Bu bağlantıdaki sayfada ders bulunamadı.", [url])
        with self.lock:
            self.tt, self.url, self.load_error = tt, url, None
        return tt

    def _failed(self, detail):
        with self.lock:
            if self.tt is None:       # keep a working timetable; only remember the error when there is none
                self.load_error = detail

    def current(self):
        """(timetable, its url), read together so a solve never mixes two pages."""
        with self.lock:
            tt, url, err = self.tt, self.url, self.load_error
        if tt is None:
            raise ApiError(503, "Ders programı sayfası henüz okunamadı; /api/reload ile tekrar deneyin.",
                           [err] if err else [])
        return tt, url

    def timetable(self):
        return self.current()[0]


def reload_url(body):
    """The optional "url" of POST /api/reload; only http(s) links with a host are accepted."""
    if not isinstance(body, dict):
        raise ApiError(400, "İstek gövdesi bir JSON nesnesi olmalı.")
    url = body.get("url")
    if url is None or (isinstance(url, str) and not url.strip()):
        return None
    if not isinstance(url, str):
        raise ApiError(400, "Bağlantı (url) metin olmalı.")
    url = url.strip()
    parts = urlsplit(url)
    if parts.scheme.lower() not in ("http", "https") or not parts.netloc:
        raise ApiError(400, "Bağlantı http:// veya https:// ile başlayan bir web adresi olmalı.", [url])
    return url


def log(msg):
    print("[web.server] " + msg, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- API bodies
def objectives():
    return [{"id": k, "label": OBJECTIVE_LABELS.get(k, label), "order": list(order)}
            for k, (label, order) in sorted(core.OBJECTIVES.items())]


def course_ects(c):
    for cur in ("2024", "2021"):
        info = (c.get("curricula") or {}).get(cur)
        if info and info.get("ects") is not None:
            return info["ects"]
    return None


def meta(tt):
    present = {str(c.get("year")) for c in tt["courses"]}
    curricula = [k for k in ("2024", "2021")
                 if any(k in (c.get("curricula") or {}) for c in tt["courses"])] or ["2024", "2021"]
    courses = [{"id": c["id"], "code": c["code"], "name": c.get("name", ""), "year": str(c.get("year")),
                "sections": [s["section"] for s in c.get("sections", [])], "ects": course_ects(c)}
               for c in sorted(tt["courses"], key=lambda c: (YEAR_COLUMNS.index(str(c.get("year")))
                                                             if str(c.get("year")) in YEAR_COLUMNS else 9, c["id"]))]
    return {
        "source_url": tt.get("source_url"),
        "fetched_at": tt.get("fetched_at"),
        "years": [y for y in YEAR_COLUMNS if y in present],
        "curricula": curricula,
        "courses": courses,
        "instructors": core.instructors(tt),
        "elective_groups": [{"name": name, "members_on_page": codes} for _, name, codes in core.groups(tt)],
        "objectives": objectives(),
        "days": [{"id": d, "label": core.DAY_TR[d]} for d in core.DAYS],
    }


LIST_FIELDS = ("retakes", "exclude", "unavailable", "avoid_courses", "avoid_instructors", "want_courses",
               "want_instructors", "extra_courses")


def shape_errors(p):
    """Type checks check_profile does not do (a browser can send anything)."""
    if not isinstance(p, dict):
        return ["profile: JSON nesnesi olmalı"]
    errs = []
    if "year" not in p:
        errs.append("year: alan eksik")
    for f in LIST_FIELDS:
        v = p.get(f)
        if v is not None and not isinstance(v, list):
            errs.append("%s: liste olmalı" % f)
        elif f != "unavailable" and v and not all(isinstance(x, str) for x in v):
            errs.append("%s: metin listesi olmalı" % f)
    for i, u in enumerate(p.get("unavailable") if isinstance(p.get("unavailable"), list) else []):
        if not isinstance(u, dict) or not all(isinstance(u.get(k), str) for k in ("day", "start", "end")):
            errs.append("unavailable[%d]: {day, start, end} metin alanları olmalı (örn. Fri, 13:00, 18:00)" % i)
        elif core._time(u["start"]) and core._time(u["end"]) and core._time(u["end"]) <= core._time(u["start"]):
            errs.append("unavailable[%d]: bitiş saati başlangıçtan sonra olmalı" % i)
    el = p.get("electives")
    if el is not None:
        if not isinstance(el, dict):
            errs.append("electives: {grup adı: ders sayısı} nesnesi olmalı")
        else:
            for g, n in el.items():
                if isinstance(n, bool) or not isinstance(n, int) or n < 0:
                    errs.append("electives: '%s' için ders sayısı 0 veya pozitif tam sayı olmalı" % g)
    gpa = p.get("gpa")
    if gpa is not None and (isinstance(gpa, bool) or not isinstance(gpa, (int, float, str))):
        errs.append("gpa: sayı ya da null olmalı")
    return errs


def room_lookup(tt):
    rooms = {}
    for c in tt["courses"]:
        for s in c.get("sections", []):
            for m in s.get("meetings", []):
                for key in (c["id"], c["code"]):
                    rooms[(key, s["section"], m["day"], m["start"], m["end"])] = m.get("room")
    return rooms


def out_meeting(m, code, section, rooms):
    return {"day": m["day"], "start": core.hhmm(m["start"]), "end": core.hhmm(m["end"]),
            "room": m.get("room", rooms.get((code, section, m["day"], m["start"], m["end"])))}


def solve(tt, body, url):
    if not isinstance(body, dict):
        raise ApiError(400, "İstek gövdesi bir JSON nesnesi olmalı.")
    raw = body.get("profile")
    errs = shape_errors(raw)
    if not errs:
        try:
            errs = core.check_profile(raw, tt)
        except (TypeError, ValueError, AttributeError, KeyError) as exc:
            errs = ["profil biçimi hatalı (%s)" % type(exc).__name__]
    obj = body.get("objective", "1")
    preset, obj_err = core.parse_objective(str(obj) if obj is not None else "")
    if obj_err:
        errs.append("objective: " + obj_err)
    n_scen = body.get("scenarios", DEFAULT_SCENARIOS)
    if n_scen is None:
        n_scen = DEFAULT_SCENARIOS
    if isinstance(n_scen, bool) or not isinstance(n_scen, int) or not 1 <= n_scen <= MAX_SCENARIOS:
        errs.append("scenarios: 1 ile %d arasında bir tam sayı olmalı" % MAX_SCENARIOS)
    if errs:
        raise ApiError(400, "Profil geçersiz.", errs)
    profile = core.add_extra_for_wanted(core.canonical_profile(raw, tt), tt)
    if profile.get("gpa") is not None:  # "2,85" / "2.85" -> 2.85 (the solver wants a number)
        profile["gpa"] = core.parse_gpa(str(profile["gpa"]))[0]

    result = core.solve(tt, profile, preset, scenarios=n_scen)
    warnings = [core.NO_COMPULSORY_WARNING] if core.no_compulsory_hint(result, profile) else []
    rooms = room_lookup(tt)
    scenarios = []
    if result.get("feasible"):
        try:
            meetings = core.check_meetings(url)    # the validator's own reading of the page, once
            report = core.verify(result, profile, url, meetings=meetings)
            alts = result.get("scenarios") or [result]
            reports = [report] + [core.verify(sc, profile, url, meetings=meetings) for sc in alts[1:]]
        except (OSError, ValueError) as exc:
            log("doğrulayıcı sayfayı okuyamadı: %s: %s" % (type(exc).__name__, exc))
            raise ApiError(503, "Doğrulama için ders programı sayfasına ulaşılamadı.",
                           ["%s: %s" % (type(exc).__name__, exc)]) from exc
        verdict = to_verdict(report)
        for i, (sc, rep) in enumerate(zip(alts, reports), 1):
            scenarios.append({"rank": i, "label": "Senaryo %d" % i,
                              "selection": out_selection(sc.get("selection", []), rooms),
                              "not_placed": out_not_placed(sc.get("not_placed", [])),
                              "score": out_score(sc, result), "verdict": to_verdict(rep)})
    else:
        reason = result.get("reason", "bilinmeyen neden")
        warnings.append("Geçerli bir seçim bulunamadı: %s" % reason)
        verdict = {"valid": False, "violations": [], "notes": ["Doğrulanacak seçim yok (çözüm bulunamadı)."]}

    o = next(x for x in objectives() if x["id"] == preset)
    return {
        "selection": out_selection(result.get("selection", []), rooms),
        "not_placed": out_not_placed(result.get("not_placed", [])),
        "notes": [str(n) for n in result.get("notes", [])],
        "warnings": warnings,
        "score": out_score(result, result),
        "verdict": verdict,
        "objective": o,
        "feasible": bool(result.get("feasible")),
        "scenarios": scenarios,
    }


def to_verdict(report):
    return {"valid": bool(report["valid"]), "violations": report.get("violations", []),
            "notes": report.get("notes", [])}


def out_selection(selection, rooms):
    return [{"code": s["code"], "section": s["section"], "name": s.get("name", ""), "ects": s.get("ects"),
             "kind": s.get("kind"),
             "meetings": [out_meeting(m, s["code"], s["section"], rooms) for m in s.get("meetings", [])]}
            for s in selection]


def out_not_placed(items):
    return [{"code": n.get("code"), "reason": n.get("reason", "")} for n in items]


def out_score(part, result):
    score = dict(part.get("score") or {})
    score.setdefault("load_cap", result.get("load_cap"))
    return score


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = "DersSec/1.0"
    state = None  # set in main()

    def log_message(self, fmt, *args):
        log("%s %s" % (self.address_string(), fmt % args))

    def send_json(self, status, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def send_error_json(self, status, message, details=()):
        self.send_json(status, {"error": message, "details": list(details)})

    def read_json(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ApiError(400, "Geçersiz Content-Length.")
        if n > MAX_BODY:
            raise ApiError(413, "İstek çok büyük.")
        raw = self.rfile.read(n) if n else b""
        try:
            return json.loads(raw.decode("utf-8")) if raw else {}
        except (UnicodeDecodeError, ValueError) as exc:
            raise ApiError(400, "İstek gövdesi geçerli JSON değil.", [str(exc)])

    def dispatch(self, method):
        path = urlsplit(self.path).path
        try:
            if path.startswith("/api/"):
                self.api(method, path)
            elif method in ("GET", "HEAD"):
                self.static(path, head=(method == "HEAD"))
            else:
                raise ApiError(405, "Bu yol için yöntem desteklenmiyor.")
        except ApiError as e:
            self.send_error_json(e.status, e.message, e.details)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            traceback.print_exc(file=sys.stderr)
            try:
                self.send_error_json(500, "Sunucuda beklenmeyen bir hata oluştu.")
            except OSError:
                pass

    def api(self, method, path):
        st = self.state
        if path == "/api/meta" and method == "GET":
            self.send_json(200, meta(st.timetable()))
        elif path == "/api/solve" and method == "POST":
            body = self.read_json()
            tt, url = st.current()
            self.send_json(200, solve(tt, body, url))
        elif path == "/api/reload" and method == "POST":
            tt = st.reload(reload_url(self.read_json()))
            self.send_json(200, {"fetched_at": tt.get("fetched_at"), "source_url": tt.get("source_url"),
                                 "courses": len(tt["courses"])})
        elif path in ("/api/meta", "/api/solve", "/api/reload"):
            raise ApiError(405, "Bu yol için yöntem desteklenmiyor.")
        else:
            raise ApiError(404, "Böyle bir API yolu yok.")

    def static(self, path, head=False):
        rel = unquote(path).lstrip("/") or "index.html"
        if rel.endswith("/"):
            rel += "index.html"
        root = os.path.realpath(STATIC_DIR)
        full = os.path.realpath(os.path.join(root, rel))
        if "\x00" in rel or os.path.commonpath([root, full]) != root:
            raise ApiError(403, "Erişim reddedildi.")
        if os.path.isdir(full):
            full = os.path.join(full, "index.html")
        if not os.path.isfile(full):
            raise ApiError(404, "Dosya bulunamadı.")
        ctype = CONTENT_TYPES.get(os.path.splitext(full)[1].lower(), "application/octet-stream")
        with open(full, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def do_GET(self):
        self.dispatch("GET")

    def do_HEAD(self):
        self.dispatch("HEAD")

    def do_POST(self):
        self.dispatch("POST")

    def do_PUT(self):
        self.dispatch("PUT")

    def do_DELETE(self):
        self.dispatch("DELETE")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="python -m web.server", description="Ders seçim web sunucusu")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--url", default=core.DEFAULT_URL)
    args = ap.parse_args(argv)

    state = State(args.url)
    log("sayfa okunuyor: %s" % args.url)
    try:
        tt = state.reload()
        log("%d ders yüklendi (%s)" % (len(tt["courses"]), tt.get("fetched_at")))
    except ApiError as e:
        log("uyarı: %s (sunucu yine de açılıyor; POST /api/reload ile tekrar deneyin)" % e.message)
    Handler.state = state
    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    httpd.daemon_threads = True
    log("http://127.0.0.1:%d/ hazır (durdurmak için Ctrl+C)" % args.port)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
