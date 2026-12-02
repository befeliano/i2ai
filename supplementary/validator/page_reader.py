"""Reading layer of the validator: live timetable page -> list of meetings.

Kept small on purpose: when the parser contract (supplementary/contracts/) exists, only this file
changes. It is written from supplementary/analysis/page_analysis.md and the page itself, NOT from the
solver or the parser code, so the validator stays an independent check.

One meeting = one div.course-card. Returned as a plain dict:
  key        "152112017-A-P1"         code, section, part  "152112017", "A", "P1" (part may be "")
  name       normalised course name   course_id  code + name (code "*" is used by two different courses)
  day        "Mon".."Fri"             start, end minutes from 00:00 (end exclusive)
  instructor normalised name or "tbd" rotation  list of normalised names (empty if none)
  year_col   "1".."4", "YL", "Dk"     templates {"2024": {...}, "2021": {...}} from the tooltip
"""
from __future__ import annotations

import html as htmllib
import re
import unicodedata
import urllib.request
from html.parser import HTMLParser

PAGE_URL = "https://savasokyay.github.io/edusync-schedule/2627-2-bahar/ders_programi.html"

DAYS = {"pazartesi": "Mon", "salı": "Tue", "sali": "Tue", "çarşamba": "Wed", "carsamba": "Wed",
        "perşembe": "Thu", "persembe": "Thu", "cuma": "Fri"}

_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


class PageReadError(ValueError):
    """The page cannot be turned into meetings (no cards, unknown day, missing attribute)."""


def norm(text: str) -> str:
    """Lower-case, drop the Turkish combining dot, fold Turkish letters to ASCII, squeeze spaces."""
    text = htmllib.unescape(text or "").replace("İ", "i").replace("I", "ı").lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = unicodedata.normalize("NFC", text).translate(_ASCII)
    return re.sub(r"\s+", " ", text).strip()


def fetch(url: str = PAGE_URL, timeout: int = 30) -> str:
    """Fetch the page live (the pipeline never uses a committed snapshot)."""
    req = urllib.request.Request(url, headers={"User-Agent": "timetable-validator/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


class _CardParser(HTMLParser):
    """Collects each course-card's attributes and the text cells of its tooltip table."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cards: list[dict] = []
        self._depth = 0          # div depth inside the current card (0 = not in a card)
        self._in_td = False
        self._cell = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "div":
            if self._depth:
                self._depth += 1
            elif "course-card" in (a.get("class") or "").split():
                self._depth = 1
                self.cards.append({"attrs": a, "cells": []})
        elif tag == "td" and self._depth:
            self._in_td, self._cell = True, ""

    def handle_endtag(self, tag):
        if tag == "div" and self._depth:
            self._depth -= 1
        elif tag == "td" and self._in_td:
            self._in_td = False
            self.cards[-1]["cells"].append(self._cell.strip())

    def handle_data(self, data):
        if self._in_td:
            self._cell += data


def _templates(cells: list[str]) -> dict:
    """Tooltip cells -> {"2024": {"type","group","semester","ects","credit"}, ...}."""
    out, cur = {}, None
    i = 0
    while i < len(cells):
        c = cells[i]
        m = re.fullmatch(r"(\d{4})sablon", c)
        if m:
            cur = out.setdefault(m.group(1), {})
            i += 1
            continue
        if c == "T + U" and i + 1 < len(cells):
            out.setdefault("_hours", cells[i + 1])
            cur = None
            i += 2
            continue
        if cur is not None and i + 1 < len(cells):
            label, value = c, cells[i + 1]
            field = {"Grup Türü": "type", "Grup": "group", "Yarıyıl": "semester",
                     "ECTS": "ects", "Kredi": "credit"}.get(label)
            if field:
                cur[field] = norm(value) if field in ("type", "group") else _num(value)
                i += 2
                continue
        i += 1
    return out


def _num(v: str):
    try:
        return int(v)
    except ValueError:
        return v


def parse(page_html: str) -> list[dict]:
    p = _CardParser()
    p.feed(page_html)
    if not p.cards:
        raise PageReadError("no course cards found on the page")
    meetings = []
    for card in p.cards:
        try:
            meetings.append(_meeting(card))
        except KeyError as e:
            key = card["attrs"].get("data-key", "?")
            raise PageReadError(f"card {key}: missing attribute {e.args[0]}") from None
    return meetings


def _day(key: str, raw: str) -> str:
    try:
        return DAYS[norm(raw)]
    except KeyError:
        raise PageReadError(f"card {key}: unknown day {raw!r} (expected Pazartesi..Cuma)") from None


def _meeting(card: dict) -> dict:
    """One course-card -> one meeting dict (KeyError if a required attribute is missing)."""
    a = card["attrs"]
    key = a["data-key"]
    parts = key.split("-")
    code, section = parts[0], parts[1] if len(parts) > 1 else ""
    part = parts[2] if len(parts) > 2 else ""
    start = int(a["data-orig-time"]) * 60 + int(a.get("data-min-in") or 0)
    length = int(a["data-min-len"]) if a.get("data-min-len") else int(a["data-span"]) * 60
    ders = norm(a.get("data-ders", ""))
    name = ders[len(norm(code)):].strip() if ders.startswith(norm(code)) else ders
    rotation_raw = norm(a.get("data-rotation-with", ""))
    return {
        "key": key, "code": code, "section": section, "part": part,
        "name": name, "course_id": f"{code}|{name}",
        "day": _day(key, a["data-orig-day"]), "start": start, "end": start + length,
        "instructor": norm(a.get("data-hoca", "")) or "tbd",
        "rotation": _split_rotation(rotation_raw),
        "year_col": a.get("data-sinif", ""),
        "templates": _templates(card["cells"]),
    }


_TITLE = r"(?:prof\. dr\.|doc\. dr\.|dr\. ogr\. uyesi|ogr\. gor\. dr\.|ogr\. gor\.|ars\. gor\.)"


def _split_rotation(text: str) -> list[str]:
    """'dr. ogr. uyesi x y prof. dr. a b' -> ['dr. ogr. uyesi x y', 'prof. dr. a b'] (split on titles)."""
    if not text:
        return []
    starts = [m.start() for m in re.finditer(_TITLE, text)] or [0]
    if starts[0] != 0:
        starts.insert(0, 0)
    return [text[s:e].strip() for s, e in zip(starts, starts[1:] + [len(text)])]


def load(url: str = PAGE_URL, html_file: str | None = None) -> list[dict]:
    """Live page by default; html_file only for offline tests on a git-ignored scratch copy."""
    if html_file:
        with open(html_file, encoding="utf-8") as f:
            return parse(f.read())
    return parse(fetch(url))
