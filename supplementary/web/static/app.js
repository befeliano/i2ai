"use strict";
// Ders Seçim Asistanı — plain JS, no framework. Page data is rendered with textContent only (never innerHTML).

// toast.js and router.js are normally loaded by index.html; if not, load them here (toasts wait for toast.js).
function loadScript(src) {
  return new Promise((res) => {
    const el = document.createElement("script");
    el.src = src; el.onload = res; el.onerror = res; document.head.append(el);
  });
}
const SCRIPTS_READY = Promise.all([
  window.Toast ? null : loadScript("toast.js"),
  (window.Router || document.querySelector('script[src="router.js"]')) ? null : loadScript("router.js"),
]);
function toast(kind, ...args) { return SCRIPTS_READY.then(() => window.Toast && window.Toast[kind](...args)); }

const HOUR_PX = 48;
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
  catch (e) { throw { message: "Sunucuya ulaşılamadı.", details: [String(e)], status: 0 }; }
  let data = null;
  try { data = await res.json(); } catch (e) { /* not JSON */ }
  if (!res.ok) {
    const details = (data && data.details) || [];
    throw { message: (data && data.error) || ("HTTP " + res.status), details, status: res.status };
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
  filter.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") ev.preventDefault();
    if (ev.key === "Escape" && filter.value) { ev.stopPropagation(); filter.value = ""; filter.dispatchEvent(new Event("input")); }
  });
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

// ------------------------------------------------------------------ inline validation
function setErr(id, msg, inputs) {
  const el = $(id);
  el.textContent = msg || ""; el.hidden = !msg;
  for (const i of inputs || []) { if (msg) i.setAttribute("aria-invalid", "true"); else i.removeAttribute("aria-invalid"); }
  return msg ? { id, el: (inputs && inputs[0]) || el } : null;
}

function validateForm() {
  const bad = [];
  const add = (x) => { if (x) bad.push(x); };
  // gpa: empty, or a number 0.00-4.00 written with . or ,
  const g = $("gpa").value.trim().replace(",", ".");
  add(setErr("err-gpa", g === "" || (/^\d(\.\d{1,2})?$/.test(g) && +g >= 0 && +g <= 4) ? "" : "Not ortalaması 0,00 ile 4,00 arasında olmalı.", [$("gpa")]));
  // busy rows: both times set and end after start
  let busyMsg = "", busyIn = [];
  [...document.querySelectorAll("#busy-rows .busy-row")].forEach((r, i) => {
    const [st, en] = r.querySelectorAll("input");
    st.removeAttribute("aria-invalid"); en.removeAttribute("aria-invalid");
    if (!st.value || !en.value) { busyMsg = busyMsg || "Aralık " + (i + 1) + ": başlangıç ve bitiş saatini yazın."; busyIn.push(!st.value ? st : en); en.setAttribute("aria-invalid", "true"); }
    else if (toMin(en.value) <= toMin(st.value)) { busyMsg = busyMsg || "Aralık " + (i + 1) + ": bitiş saati başlangıçtan sonra olmalı."; busyIn.push(en); en.setAttribute("aria-invalid", "true"); }
  });
  const be = $("err-busy"); be.textContent = busyMsg; be.hidden = !busyMsg;
  if (busyMsg) bad.push({ id: "err-busy", el: busyIn[0] });
  // elective counts: whole numbers 0-9
  const ev = [...document.querySelectorAll("#electives input[data-group]")].filter((i) => !/^[0-9]$/.test(i.value.trim()));
  add(setErr("err-electives", ev.length ? "Seçmeli ders sayısı 0 ile 9 arasında bir sayı olmalı." : "",
    [...document.querySelectorAll("#electives input[data-group]")].map((i) => i)));
  ev.forEach((i) => i.setAttribute("aria-invalid", "true"));
  [...document.querySelectorAll("#electives input[data-group]")].filter((i) => !ev.includes(i)).forEach((i) => i.removeAttribute("aria-invalid"));
  // a course cannot be both a retake and already passed
  const both = pickers.retakes.values().filter((c) => pickers.passed.values().includes(c));
  const bothW = pickers.want.values().filter((c) => pickers.passed.values().includes(c));
  const names = (codes) => codes.map((c) => { const m = META.courses.find((x) => x.id === c); return m ? m.name : c; }).join(", ");
  add(setErr("err-courses", both.length ? "Hem tekrar hem geçilmiş seçildi: " + names(both) + "."
    : bothW.length ? "Hem istediğim hem geçilmiş seçildi: " + names(bothW) + "." : "", []));
  if (bad.length && bad[0].id === "err-courses") bad[0].el = $("err-courses");
  return bad;
}

function focusFirst(bad) {
  const adv = $("advanced");
  const first = bad[0];
  if (first.id === "err-gpa") adv.open = true;
  const t = first.el;
  if (t && t.closest) { const d = t.closest("details"); if (d) d.open = true; }
  if (t && t.focus) t.focus();
  if (t && t.scrollIntoView) t.scrollIntoView({ block: "center" });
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
const KIND = { retake: "Tekrar", compulsory: "Zorunlu", elective: "Seçmeli", optional: "Ek" };

function currColor(curriculum) { return CURR_COLOR[String(curriculum)] || "var(--curr-other)"; }
function isLab(s) { return /\bLAB/i.test(s.name || ""); }
function badges(s) {
  const out = [];
  if (KIND[s.kind]) out.push(h("span", { class: "tag tag-" + s.kind, text: KIND[s.kind] }));
  if (isLab(s)) out.push(h("span", { class: "tag", text: "Lab" }));
  return out;
}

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
        }, h("b", { text: s.name || s.code }),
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
      h("div", { class: "c-meta" }, badges(s), h("span", { text: (s.ects ?? "-") + " AKTS" }))),
    h("div", { class: "c-time-container" }, s.meetings.map((m) => h("div", { class: "c-time", text: dayLabel(m.day) + " " + m.start + "–" + m.end }))),
    h("div", { class: "c-room-container" }, s.meetings.map((m) => h("div", { class: "c-room", text: m.room || "-" }))));
}

// scenario helpers
function changesVs(base, sc) {
  const bySec = (sel) => new Map(sel.map((x) => [x.code, x.section]));
  const a = bySec(base), b = bySec(sc), out = [];
  for (const [code, sec] of b) {
    if (!a.has(code)) out.push("+" + code + " " + sec);
    else if (a.get(code) !== sec) out.push(code + " " + a.get(code) + "→" + sec);
  }
  for (const code of a.keys()) if (!b.has(code)) out.push("−" + code);
  return out;
}

function statLine(sc, label) {
  return [
    h("span", { class: "stat" }, "AKTS ", h("b", { text: String(sc.ects ?? "-") }), sc.load_cap ? " / " + sc.load_cap : ""),
    sc.load_cap ? h("span", { class: "bar" + (sc.ects > sc.load_cap ? " over" : ""), title: "AKTS / üst sınır" },
      h("i", { style: "width:" + Math.min(100, Math.round(100 * sc.ects / sc.load_cap)) + "%" })) : null,
    h("span", { class: "stat" }, "Gün ", h("b", { text: String(sc.days ?? "-") })),
    h("span", { class: "stat" }, "Boşluk ", h("b", { text: String(sc.gaps ?? "-") })),
    h("span", { class: "stat" }, "Tercih ", h("b", { text: String(sc.prefs ?? "-") })),
    label ? h("span", { class: "stat" }, "Hedef ", h("b", { text: label })) : null,
  ];
}

function verdictBadge(feasible, v) {
  if (!feasible) return h("span", { class: "badge bad", text: "Çözüm bulunamadı" });
  return v.valid ? h("span", { class: "badge ok", text: "Doğrulandı" })
    : h("span", { class: "badge bad", text: "İhlal var (" + v.violations.length + ")" });
}

function scenarioPanel(profile, r, sc, idx, all, dir) {
  const color = currColor(profile.curriculum);
  const v = sc.verdict || { valid: false, violations: [], notes: [] };
  const out = [];
  if (all.length > 1) {
    const ch = idx === 0 ? [] : changesVs(all[0].selection, sc.selection);
    const text = idx === 0 ? "En iyi seçim." : ch.length ? "Senaryo 1'den farklar: " + ch.slice(0, 8).join(", ") + (ch.length > 8 ? " …" : "")
      : "Senaryo 1 ile aynı dersler.";
    out.push(h("p", { class: "diff", text }));
  }
  if (v.violations && v.violations.length) out.push(msgBox("error", "Doğrulayıcı ihlalleri", v.violations));
  if (!sc.selection.length) {
    out.push(h("div", { class: "empty" }, r.feasible ? "Bu dönem için yerleştirilecek ders yok." : "Seçim üretilemedi; uyarılara bakın."));
  } else {
    out.push(h("h3", { text: "Seçilen dersler" }),
      h("div", { class: "cards" }, sc.selection.map((s) => courseCard(s, color))),
      h("div", { class: "legend-bar" },
        h("span", { text: "Müfredat " + profile.curriculum, style: "color:" + color }),
        h("span", { text: "Renk çubuğu ve ders kodu müfredatı gösterir." })),
      h("h3", { text: "Haftalık program", id: "sec-weekly" }), weekGrid(sc.selection, color));
  }
  if (sc.not_placed && sc.not_placed.length) {
    out.push(h("h3", { text: "Yerleştirilemeyenler", id: "sec-notplaced" }), h("div", { class: "scroll" }, h("table", {},
      h("thead", {}, h("tr", {}, h("th", { text: "Kod" }), h("th", { text: "Neden" }))),
      h("tbody", {}, sc.not_placed.map((n) => h("tr", {}, h("td", { text: n.code }), h("td", { text: n.reason })))))));
  }
  const notes = [...(idx === 0 ? (r.notes || []) : []), ...(v.notes || [])];
  if (notes.length) out.push(msgBox("note", "Notlar", notes));
  return h("div", { class: "panel fade" + (dir > 0 ? " slide-next" : dir < 0 ? " slide-prev" : ""), id: "scenario-panel", role: "tabpanel" }, out);
}

function renderResult(profile, r) {
  const all = (r.scenarios && r.scenarios.length) ? r.scenarios.map((s, i) => Object.assign({ label: "Senaryo " + (i + 1) }, s))
    : [{ label: "Senaryo 1", selection: r.selection, not_placed: r.not_placed, score: r.score, verdict: r.verdict }];
  let cur = 0, chosen = 0;
  const sticky = h("div", { class: "sticky-summary", id: "sec-scenarios" });
  const holder = h("div", {});
  const label = r.objective ? r.objective.label : null;

  function show(i, focusTab) {
    const dir = i === cur ? 0 : i > cur ? 1 : -1;
    cur = i;
    const sc = all[i];
    const summary = h("div", { class: "summary" }, verdictBadge(r.feasible, sc.verdict || { valid: false, violations: [] }),
      r.feasible ? statLine(sc.score || {}, label) : null);
    const kids = [summary];
    if (all.length > 1) {
      const tabs = h("div", { class: "tabs", role: "tablist", "aria-label": "Senaryolar" }, all.map((x, k) => h("button", {
        type: "button", role: "tab", id: "tab-" + k, "aria-selected": String(k === i), tabindex: k === i ? "0" : "-1",
        "aria-controls": "scenario-panel", text: x.label + (k === chosen ? " (seçili)" : ""),
        class: "tab" + (k === chosen ? " is-chosen" : ""),
        onclick: () => show(k, false),
        onkeydown: (ev) => {
          const d = ev.key === "ArrowRight" ? 1 : ev.key === "ArrowLeft" ? -1 : 0;
          if (d) { ev.preventDefault(); show((i + d + all.length) % all.length, true); }
        },
      })));
      kids.push(tabs);
    }
    sticky.replaceChildren(...kids);
    const chooseBar = h("div", { class: "choose-bar no-print" }, all.length < 2 ? null : (i === chosen
      ? h("span", { class: "badge ok", text: "Seçili senaryo" })
      : h("button", { type: "button", class: "btn primary", text: "Bu senaryoyu seç", onclick: () => {
          chosen = i; toast("success", "Senaryo seçildi", all[i].label + " indirme ve yazdırma için seçildi"); show(i, false); } })));
    holder.replaceChildren(chooseBar, scenarioPanel(profile, r, sc, i, all, dir));
    if (focusTab) $("tab-" + i).focus();
  }

  const out = [];
  if (r.warnings && r.warnings.length) out.push(msgBox("warn", "Uyarılar", r.warnings));
  out.push(sticky, h("div", { class: "card" }, holder));
  out.push(h("div", { class: "card no-print" }, h("div", { class: "dl" },
    h("button", { type: "button", class: "btn", text: "Profil (JSON)", onclick: () => download("profil.json", profile) }),
    h("button", { type: "button", class: "btn", text: "Seçim (JSON)", onclick: () => download("secim.json", { chosen: all[chosen].label, selection: all[chosen].selection,
      not_placed: all[chosen].not_placed, score: all[chosen].score, verdict: all[chosen].verdict, objective: r.objective }) }),
    h("button", { type: "button", class: "btn", text: "Yazdır", onclick: () => { show(chosen, false); window.print(); } }))));
  show(0, false);
  $("result-body").replaceChildren(...out);
  $("result-body").hidden = false;
  $("result-body").removeAttribute("aria-busy");
  $("placeholder").hidden = true;
}

function showSkeleton() {
  $("result-body").replaceChildren(
    h("div", { class: "card skeleton", role: "status" }, h("span", { class: "sr", text: "Hesaplanıyor…" }),
      h("div", { class: "sk sk-line wide" }), h("div", { class: "sk sk-line" }),
      h("div", { class: "sk-cards" }, [1, 2, 3, 4].map(() => h("div", { class: "sk sk-card" }))),
      h("div", { class: "sk sk-grid" })));
  $("result-body").setAttribute("aria-busy", "true");
  $("result-body").hidden = false;
  $("placeholder").hidden = true;
}

function showFormErrors(title, details) {
  const box = $("form-errors");
  box.replaceChildren(title, ...(details || []).length ? [h("ul", {}, details.map((d) => h("li", { text: d })))] : []);
  box.hidden = false;
  box.scrollIntoView({ block: "nearest" });
}
function clearFormErrors() { $("form-errors").hidden = true; $("form-errors").replaceChildren(); }

function renderError(e, retry) {
  const box = msgBox("error", e.message || "Bir hata oluştu.", e.details);
  const kids = [box];
  if (retry && (e.status === 503 || e.status === 0 || e.status >= 500)) {
    kids.push(h("button", { type: "button", class: "btn", text: "Tekrar dene", onclick: retry }));
  }
  $("result-body").replaceChildren(h("div", { class: "card" }, kids));
  $("result-body").removeAttribute("aria-busy");
  $("result-body").hidden = false;
  $("placeholder").hidden = true;
}

// ------------------------------------------------------------------ wiring
async function loadMeta() {
  try {
    META = await api("/api/meta");
    $("load-error").hidden = true;
    buildForm(META);
    $("source-url").value = META.source_url || "";
    $("loaded-at").textContent = "Yüklendi: " + fmtDate(META.fetched_at);
    return true;
  } catch (e) {
    const box = $("load-error");
    box.replaceChildren(e.message || "Ders programı yüklenemedi.", ...(e.details || []).map((d) => h("div", { text: d })),
      h("div", {}, h("button", { type: "button", class: "btn small", text: "Tekrar dene", onclick: async () => {
        try { await api("/api/reload", {}); } catch (e2) { /* meta below reports the problem */ }
        loadMeta();
      } })));
    box.hidden = false;
    $("source-info").textContent = "Ders programı yüklenemedi";
    toast("error", e.status === 503 ? "Ders sayfasına ulaşılamadı (503)" : e.message || "Ders programı yüklenemedi.", (e.details || []).slice(0, 1));
    return false;
  }
}

$("busy-add").addEventListener("click", () => { if (META) addBusyRow(); });

let SOLVING = false;
async function runSolve() {
  if (!META || SOLVING) return;
  const btn = $("solve-btn");
  clearFormErrors();
  const bad = validateForm();
  if (bad.length) { focusFirst(bad); return; }
  const profile = collectProfile();
  const sel = document.querySelector("input[name=objective]:checked");
  SOLVING = true; btn.disabled = true; btn.textContent = "Hesaplanıyor…";
  showSkeleton();
  try {
    const result = await api("/api/solve", { profile, objective: sel ? sel.value : "1", scenarios: 3 });
    LAST = { profile, result };
    renderResult(profile, result);
    const v = result.verdict || {};
    if (!result.feasible) toast("error", "Çözüm bulunamadı", (result.warnings || []).slice(0, 1));
    else if (v.valid) toast("success", "Program hazır", (result.scenarios || []).length + " senaryo, doğrulandı");
    else toast("error", "Doğrulayıcı seçimi geçersiz buldu", (v.violations || []).slice(0, 3));
  } catch (e) {
    if (e.status === 400) {
      showFormErrors(e.message || "Profil geçersiz.", e.details);
      const dd = e.details || [];
      toast("error", e.message || "Profil geçersiz.", dd.length ? [dd[0]] : [],
        dd.length > 1 ? "(" + dd.length + " sorun)" : dd.length === 1 ? "(1 sorun)" : "");
      if (LAST) renderResult(LAST.profile, LAST.result); else { $("result-body").hidden = true; $("placeholder").hidden = false; }
    } else {
      renderError(e, runSolve);
      toast("error", e.status === 503 ? "Ders sayfasına ulaşılamadı (503)" : e.message || "Bir hata oluştu.", (e.details || []).slice(0, 1));
    }
  } finally { SOLVING = false; btn.disabled = false; btn.textContent = "En iyi seçimi bul"; }
}

$("form").addEventListener("submit", (ev) => { ev.preventDefault(); runSolve(); });
// validate while editing, but only fields already shown with an error are re-checked live
$("form").addEventListener("input", () => { if (META && [...document.querySelectorAll(".err")].some((e) => !e.hidden && e.closest("#form"))) validateForm(); });
$("form").addEventListener("change", () => { if (META) validateForm(); });

async function reloadSource() {
  const btn = $("reload-btn"), url = $("source-url").value.trim(), err = $("err-url");
  err.hidden = true;
  if (!url) { err.textContent = "Bir bağlantı yazın."; err.hidden = false; return; }
  btn.disabled = true; btn.textContent = "Yükleniyor…";
  try {
    await api("/api/reload", { url });
    const ok = await loadMeta();   // fresh /api/meta; the form is rebuilt only after a successful reload
    if (ok) toast("success", "Sayfa yüklendi", META.courses.length + " ders");
    if (ok && META.source_url && META.source_url !== url) {
      err.textContent = "Sunucu bu bağlantıyı kullanmadı; yüklenen sayfa: " + META.source_url;
      err.hidden = false;
    }
  } catch (e) {
    err.replaceChildren(e.message || "Yüklenemedi.", ...(e.details || []).map((d) => h("div", { text: d })));
    err.hidden = false;   // the old timetable stays in use
    const dd = e.details || [];
    toast("error", e.status === 503 ? "Sayfa yüklenemedi (503)" : e.message || "Yüklenemedi.", dd.length ? [dd[0]] : [],
      dd.length > 1 ? "(" + dd.length + " ayrıntı)" : "");
  } finally { btn.disabled = false; btn.textContent = "Yükle"; }
}
$("reload-btn").addEventListener("click", reloadSource);
$("source-url").addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); reloadSource(); } });

loadMeta().then((ok) => { if (ok) toast("success", "Sayfa yüklendi", META.courses.length + " ders"); });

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
