"use strict";
// Ders Seçim Asistanı — plain JS, no framework. Page data is rendered with textContent only (never innerHTML).

const HOUR_PX = 44;
let META = null;
let LAST = null; // {profile, result}

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "style") el.style.cssText = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) {
    if (kid === null || kid === undefined || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
const $ = (id) => document.getElementById(id);
const toMin = (t) => { const [a, b] = t.split(":"); return (+a) * 60 + (+b); };

async function api(path, body) {
  const opt = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  let res;
  try { res = await fetch(path, opt); }
  catch (e) { throw { message: "Sunucuya ulaşılamadı.", details: [String(e)] }; }
  let data = null;
  try { data = await res.json(); } catch (e) { /* not JSON */ }
  if (!res.ok) {
    const details = (data && data.details) || [];
    if (res.status === 503) details.push("Ders programı sayfasına ulaşılamadı; “Sayfayı yeniden yükle” ile tekrar deneyin.");
    throw { message: (data && data.error) || ("HTTP " + res.status), details };
  }
  return data;
}

// ------------------------------------------------------------------ form
const pickers = {}; // name -> {values(): [...]}

function makePicker(boxId, countId, items) {
  const box = $(boxId), count = $(countId);
  const filter = h("input", { type: "text", placeholder: "Ara…", "aria-label": "Ara" });
  const list = h("div", { class: "picker-list" });
  const rows = items.map((it) => {
    const cb = h("input", { type: "checkbox", value: it.value });
    cb.addEventListener("change", update);
    const row = h("label", {}, cb, h("code", { text: it.code || "" }), h("span", { text: it.label }));
    row._key = (it.value + " " + it.label).toLocaleLowerCase("tr");
    list.append(row);
    return { row, cb };
  });
  function update() { const n = rows.filter((r) => r.cb.checked).length; count.textContent = n ? String(n) : ""; }
  filter.addEventListener("input", () => {
    const q = filter.value.toLocaleLowerCase("tr").trim();
    rows.forEach((r) => { r.row.hidden = q && !r.row._key.includes(q); });
  });
  box.replaceChildren(h("div", { class: "picker" }, filter, list));
  return { values: () => rows.filter((r) => r.cb.checked).map((r) => r.cb.value) };
}

function addBusyRow(day, start, end) {
  const daySel = h("select", { "aria-label": "Gün" }, META.days.map((d) => h("option", { value: d.id, text: d.label })));
  if (day) daySel.value = day;
  const s = h("input", { type: "time", value: start || "09:00", "aria-label": "Başlangıç" });
  const e = h("input", { type: "time", value: end || "12:00", "aria-label": "Bitiş" });
  const row = h("div", { class: "busy-row" }, daySel, s, e,
    h("button", { type: "button", class: "x", title: "Sil", "aria-label": "Aralığı sil", text: "×", onclick: () => row.remove() }));
  row._get = () => ({ day: daySel.value, start: s.value, end: e.value });
  $("busy-rows").append(row);
}

function buildForm(meta) {
  $("year").replaceChildren(...meta.years.map((y) => h("option", {
    value: y, text: y === "YL" ? "Yüksek lisans" : y === "Dk" ? "Doktora" : y + ". sınıf" })));
  $("curriculum").replaceChildren(...meta.curricula.map((c) => h("option", { value: c, text: c })));
  $("curriculum").value = meta.curricula.includes("2024") ? "2024" : meta.curricula[0];

  $("objective").replaceChildren(...meta.objectives.map((o, i) => h("label", {},
    h("input", { type: "radio", name: "objective", value: o.id, checked: i === 0 }),
    h("span", { text: o.label }),
    h("small", { text: o.order.map((k) => ({ ects: "AKTS", prefs: "tercih", compact: "sıkışık" }[k] || k)).join(" › ") }))));

  $("busy-rows").replaceChildren();

  $("electives").replaceChildren(...meta.elective_groups.map((g) => {
    const inp = h("input", { type: "number", min: "0", max: "9", step: "1", value: "0", "data-group": g.name, "aria-label": g.name });
    return h("div", { class: "elective" },
      h("div", {}, g.name, h("small", { text: g.members_on_page.length + " ders sayfada" })), inp);
  }));
  if (!meta.elective_groups.length) $("electives").textContent = "Sayfada seçmeli grup yok.";

  const courseItems = meta.courses.map((c) => ({
    value: c.id, code: c.code, label: c.name + (c.year ? " (" + c.year + ")" : "") }));
  pickers.want = makePicker("p-want", "c-want", courseItems);
  pickers.retakes = makePicker("p-retakes", "c-retakes", courseItems);
  pickers.passed = makePicker("p-passed", "c-passed", courseItems);
  pickers.avoid = makePicker("p-avoid", "c-avoid", meta.instructors.map((n) => ({ value: n, label: n })));

  $("source-info").textContent = "Kaynak: " + (meta.source_url || "?") + " · Okundu: " + fmtDate(meta.fetched_at);
}

function fmtDate(iso) {
  const d = new Date(iso);
  return isNaN(d) ? String(iso || "?") : d.toLocaleString("tr-TR");
}

function collectProfile() {
  const gpaText = $("gpa").value.trim();
  const electives = {};
  document.querySelectorAll("#electives input[data-group]").forEach((i) => {
    const n = parseInt(i.value, 10);
    if (n > 0) electives[i.getAttribute("data-group")] = n;
  });
  return {
    year: $("year").value,
    curriculum: $("curriculum").value,
    gpa: gpaText === "" ? null : gpaText,
    retakes: pickers.retakes.values(),
    exclude: pickers.passed.values(),
    unavailable: [...document.querySelectorAll("#busy-rows .busy-row")].map((r) => r._get())
      .filter((u) => u.start && u.end),
    avoid_courses: [],
    avoid_instructors: pickers.avoid.values(),
    want_courses: pickers.want.values(),
    want_instructors: [],
    electives,
    extra_courses: [],
  };
}

// ------------------------------------------------------------------ results
function msgBox(kind, title, items) {
  const list = (items || []).filter(Boolean);
  return h("div", { class: "msg " + kind }, title, list.length ? h("ul", {}, list.map((t) => h("li", { text: t }))) : null);
}

function dayLabel(id) { const d = META.days.find((x) => x.id === id); return d ? d.label : id; }

function meetingText(m) {
  return dayLabel(m.day) + " " + m.start + "–" + m.end + (m.room ? " · " + m.room : "");
}

const CURR_COLOR = { "2024": "var(--curr-2024)", "2021": "var(--curr-2021)" };
const KIND = { retake: "Tekrar", compulsory: "Zorunlu", elective: "Seçmeli", optional: "İsteğe bağlı" };
const KIND_FLAG = { compulsory: "💎", elective: "🧩" };  // the source page's flags; other kinds get a text tag

function currColor(curriculum) { return CURR_COLOR[String(curriculum)] || "var(--curr-other)"; }
function isLab(s) { return /\bLAB/i.test(s.name || ""); }
function flags(s) { return KIND_FLAG[s.kind] || ""; }
function tags(s) { return [KIND[s.kind] ? KIND[s.kind].toLocaleLowerCase("tr") : null, isLab(s) ? "lab" : null].filter(Boolean).join(" · "); }

function weekGrid(selection, color) {
  const all = selection.flatMap((s) => s.meetings);
  let from = 9, to = 21;
  for (const m of all) {
    from = Math.min(from, Math.floor(toMin(m.start) / 60));
    to = Math.max(to, Math.ceil(toMin(m.end) / 60));
  }
  const total = (to - from) * HOUR_PX;
  const hours = h("div", { class: "hours", style: "height:" + total + "px" });
  for (let i = 0; i < to - from; i++) {
    hours.append(h("div", { class: "time-label", style: "top:" + i * HOUR_PX + "px;height:" + HOUR_PX + "px",
      text: String(from + i).padStart(2, "0") + ":00" }));
  }
  const cols = META.days.map((d, di) => {
    const col = h("div", { class: "col" + (di % 2 ? " alt" : ""), style: "height:" + total + "px;--hh:" + HOUR_PX + "px" });
    for (const s of selection) {
      for (const m of s.meetings) {
        if (m.day !== d.id) continue;
        const top = (toMin(m.start) - from * 60) * HOUR_PX / 60;
        const ht = Math.max(18, (toMin(m.end) - toMin(m.start)) * HOUR_PX / 60 - 2);
        col.append(h("div", {
          class: "block", title: s.name + " (" + s.code + ") — " + s.section + " — " + meetingText(m),
          style: "top:" + top + "px;height:" + ht + "px;border-left-color:" + color,
        }, h("b", {}, h("i", { text: flags(s) ? flags(s) + " " : "" }), s.name || s.code),
          h("span", { text: s.section + " · " + m.start + "–" + m.end + (m.room ? " · " + m.room : "") })));
      }
    }
    return col;
  });
  return h("div", { class: "scroll" }, h("div", { class: "grid" },
    h("div", { class: "class-header" }), META.days.map((d) => h("div", { class: "class-header", text: d.label })),
    hours, cols));
}

function download(name, obj) {
  const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" });
  const a = h("a", { href: URL.createObjectURL(blob), download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

function courseCard(s, color) {
  const tip = [KIND[s.kind], s.ects != null ? s.ects + " AKTS" : null].filter(Boolean).join(" · ");
  return h("div", { class: "course-card", title: tip },
    h("div", { class: "card-color-bar", style: "background:" + color }),
    h("div", { class: "card-main" },
      h("div", { class: "c-code", style: "color:" + color, text: s.code }),
      h("div", { class: "c-name" }, s.name || s.code, h("span", { class: "c-sube", text: " (" + s.section + ")" })),
      h("div", { class: "c-meta", text: [flags(s), tags(s), (s.ects ?? "-") + " AKTS"].filter(Boolean).join(" · ") })),
    h("div", { class: "c-time-container" }, s.meetings.map((m) => h("div", { class: "c-time", text: dayLabel(m.day) + " " + m.start + "–" + m.end }))),
    h("div", { class: "c-room-container" }, s.meetings.map((m) => h("div", { class: "c-room", text: m.room || "-" }))));
}

function renderResult(profile, r) {
  const out = [];
  const v = r.verdict || { valid: false, violations: [] };
  const sc = r.score || {};
  const ects = sc.ects, cap = sc.load_cap;
  const verdictBadge = !r.feasible ? h("span", { class: "badge bad", text: "Çözüm bulunamadı" })
    : v.valid ? h("span", { class: "badge ok", text: "✓ Doğrulandı" })
    : h("span", { class: "badge bad", text: "✗ İhlal var (" + v.violations.length + ")" });
  const pct = cap ? Math.min(100, Math.round(100 * ects / cap)) : 0;
  out.push(h("div", { class: "card" },
    h("div", { class: "summary" }, verdictBadge, !r.feasible ? null : [
      h("span", { class: "stat" }, "AKTS ", h("b", { text: String(ects ?? "-") }), cap ? " / " + cap : ""),
      cap ? h("span", { class: "bar" + (ects > cap ? " over" : ""), title: "AKTS / üst sınır" }, h("i", { style: "width:" + pct + "%" })) : null,
      h("span", { class: "stat" }, "Gün: ", h("b", { text: String(sc.days ?? "?") })),
      h("span", { class: "stat" }, "Boşluk: ", h("b", { text: String(sc.gaps ?? "?") })),
      h("span", { class: "stat" }, "Tercih: ", h("b", { text: String(sc.prefs ?? "?") })),
      r.objective ? h("span", { class: "stat" }, "Hedef: ", h("b", { text: r.objective.label })) : null]),
    v.violations.length ? msgBox("error", "Doğrulayıcı ihlalleri:", v.violations) : null));

  if (r.warnings && r.warnings.length) out.push(msgBox("warn", "Uyarılar", r.warnings));

  if (r.selection.length) {
    const color = currColor(profile.curriculum);
    out.push(h("div", { class: "card" }, h("h3", { text: "Seçilen dersler" }),
      h("div", { class: "cards" }, r.selection.map((s) => courseCard(s, color))),
      h("div", { class: "legend-bar" },
        h("span", { text: "Müfredat " + profile.curriculum, style: "color:" + color }),
        h("span", { text: "💎 zorunlu" }), h("span", { text: "🧩 seçmeli" }))));
    out.push(h("div", { class: "card" }, h("h3", { text: "Haftalık program" }), weekGrid(r.selection, color)));
  }

  if (r.not_placed && r.not_placed.length) {
    out.push(h("div", { class: "card" }, h("h3", { text: "Yerleştirilemeyenler" }), h("div", { class: "scroll" }, h("table", {},
      h("thead", {}, h("tr", {}, h("th", { text: "Kod" }), h("th", { text: "Neden" }))),
      h("tbody", {}, r.not_placed.map((n) => h("tr", {}, h("td", { text: n.code }), h("td", { text: n.reason }))))))));
  }

  const notes = [...(r.notes || []), ...((v.notes) || [])];
  if (notes.length) out.push(msgBox("note", "Notlar", notes));

  out.push(h("div", { class: "card" }, h("h3", { text: "İndir" }), h("div", { class: "dl" },
    h("button", { type: "button", class: "btn secondary", text: "Profil (JSON)", onclick: () => download("profil.json", profile) }),
    h("button", { type: "button", class: "btn secondary", text: "Seçim (JSON)", onclick: () => download("secim.json", r) }))));

  $("result-body").replaceChildren(...out);
  $("result-body").hidden = false;
  $("placeholder").hidden = true;
}

function renderError(e) {
  $("result-body").replaceChildren(msgBox("error", e.message || "Bir hata oluştu.", e.details));
  $("result-body").hidden = false;
  $("placeholder").hidden = true;
}

// ------------------------------------------------------------------ wiring
async function loadMeta() {
  try {
    META = await api("/api/meta");
    $("load-error").hidden = true;
    buildForm(META);
  } catch (e) {
    const box = $("load-error");
    box.replaceChildren(e.message || "Ders programı yüklenemedi.", ...(e.details || []).map((d) => h("div", { text: d })));
    box.hidden = false;
    $("source-info").textContent = "Ders programı yüklenemedi";
  }
}

$("busy-add").addEventListener("click", () => { if (META) addBusyRow(); });

$("form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  if (!META) return;
  const btn = $("solve-btn");
  const profile = collectProfile();
  const sel = document.querySelector("input[name=objective]:checked");
  btn.disabled = true; btn.textContent = "Hesaplanıyor…";
  try {
    const result = await api("/api/solve", { profile, objective: sel ? sel.value : "1" });
    LAST = { profile, result };
    renderResult(profile, result);
  } catch (e) { renderError(e); }
  finally { btn.disabled = false; btn.textContent = "En iyi seçimi bul"; }
});

$("reload-btn").addEventListener("click", async () => {
  const btn = $("reload-btn");
  btn.disabled = true; btn.textContent = "Yükleniyor…";
  try { await api("/api/reload", {}); await loadMeta(); }
  catch (e) { renderError(e); }
  finally { btn.disabled = false; btn.textContent = "Sayfayı yeniden yükle"; }
});

loadMeta();

// ------------------------------------------------------------------ theme: Sistem -> Açık -> Koyu, saved in localStorage
const THEMES = [["system", "Sistem"], ["light", "Açık"], ["dark", "Koyu"]];
function savedTheme() { try { const t = localStorage.getItem("theme"); return t === "light" || t === "dark" ? t : "system"; } catch (e) { return "system"; } }
function applyTheme(t) {
  if (t === "system") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.setAttribute("data-theme", t);
  $("theme-btn").textContent = "Tema: " + THEMES.find((x) => x[0] === t)[1];
}
$("theme-btn").addEventListener("click", () => {
  const cur = savedTheme(), next = THEMES[(THEMES.findIndex((x) => x[0] === cur) + 1) % THEMES.length][0];
  try { if (next === "system") localStorage.removeItem("theme"); else localStorage.setItem("theme", next); } catch (e) { /* private mode */ }
  applyTheme(next);
});
applyTheme(savedTheme());
