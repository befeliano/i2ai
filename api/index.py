"""Vercel entry point for the course-picker web page (branch vercel-deploy only).

Wraps supplementary/web/server.py unchanged: Vercel's Python runtime runs a BaseHTTPRequestHandler
subclass named `handler`. Every path (static page and /api/*) is rewritten here by vercel.json.
The timetable is fetched live on the first request of each instance (cold start), like the local server
does at start-up. A link loaded with "Yükle" (POST /api/reload) lives only in that instance.
"""
import os
import sys
from urllib.parse import parse_qs, urlsplit

SUPP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "supplementary"))
if SUPP not in sys.path:
    sys.path.insert(0, SUPP)

from tool import core  # noqa: E402
from web import server as _server  # noqa: E402

_STATE = _server.State(core.DEFAULT_URL)


class handler(_server.Handler):
    state = _STATE

    def dispatch(self, method):
        # vercel.json rewrites /<path> to /api/index?__p=/<path>; restore the original path for Handler.
        parts = urlsplit(self.path)
        self._seen = self.path
        if "__p=" in parts.query:
            self.path = (parse_qs(parts.query).get("__p") or ["/"])[0] or "/"
        if self.state.tt is None:
            try:
                self.state.reload()
            except _server.ApiError as exc:  # served as a clear 503 by Handler.api, as locally
                _server.log("uyarı: %s" % exc.message)
        super().dispatch(method)

    def send_error_json(self, status, message, details=()):
        if status == 404:  # TEMP debug: show the path Vercel handed us
            details = list(details) + ["seen=" + getattr(self, "_seen", "?"), "path=" + self.path]
        super().send_error_json(status, message, details)
