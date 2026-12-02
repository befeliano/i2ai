"use strict";
// Hash router (#/, #/panel, #/hakkinda, #/iletisim), nav active state, sidebar drawer, panel anchors, logo loader.
(function () {
  const ROUTES = { "": "home", "/": "home", "/panel": "panel", "/hakkinda": "about", "/iletisim": "contact" };
  const TITLES = { home: "Ana Sayfa", panel: "Panel", about: "Hakkında", contact: "İletişim" };
  const $ = (id) => document.getElementById(id);
  let current = null;

  function routeFromHash() {
    const p = location.hash.replace(/^#/, "");
    return ROUTES[p] || "home";
  }

  function closeDrawer() {
    const sb = $("sidebar"), tg = $("sidebar-toggle");
    if (sb) sb.classList.remove("is-open");
    if (tg) tg.setAttribute("aria-expanded", "false");
  }

  function apply(first) {
    const route = routeFromHash();
    const changed = route !== current;
    current = route;
    document.body.setAttribute("data-route", route);
    for (const page of document.querySelectorAll("main .page")) page.hidden = page.id !== "page-" + route;
    for (const a of document.querySelectorAll("#main-nav a[data-route], #sidebar a.side-link[data-route]")) {
      const on = a.getAttribute("data-route") === route;
      a.classList.toggle("is-active", on);
      if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    }
    document.title = "ESOGU Ders Seçim Asistanı - " + TITLES[route];
    closeDrawer();
    if (changed && !first) {
      window.scrollTo(0, 0);
      const m = $("main");
      if (m) m.focus({ preventScroll: true });
    }
  }

  function goPanel() {
    if (location.hash !== "#/panel") location.hash = "#/panel";
    else apply(false);
  }

  function initAnchors() {
    for (const a of document.querySelectorAll("#side-anchors a.side-anchor[data-anchor]")) {
      a.addEventListener("click", (ev) => {
        ev.preventDefault();
        goPanel();
        closeDrawer();
        const target = $(a.getAttribute("data-anchor")) || $("results");
        setTimeout(() => { if (target && target.scrollIntoView) target.scrollIntoView({ behavior: "smooth", block: "start" }); }, 30);
      });
    }
  }

  function initDrawer() {
    const sb = $("sidebar"), tg = $("sidebar-toggle"), bd = $("sidebar-backdrop");
    if (tg && sb) tg.addEventListener("click", () => {
      const open = sb.classList.toggle("is-open");
      tg.setAttribute("aria-expanded", String(open));
    });
    if (bd) bd.addEventListener("click", closeDrawer);
    document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") closeDrawer(); });
    if (sb) sb.addEventListener("click", (ev) => { if (ev.target.closest && ev.target.closest("a")) closeDrawer(); });
  }

  // Logo: the PNG is optional (git-ignored). Insert it only after a successful load; otherwise keep the text wordmark.
  function initLogo() {
    const brand = $("brand");
    if (!brand || brand.dataset.logoInit) return;   // guard: router.js may be loaded twice
    brand.dataset.logoInit = "1";
    const img = new Image();
    img.onload = () => {
      if ($("brand-logo")) return;
      const el = document.createElement("img");
      el.id = "brand-logo";
      el.alt = "ESOGU";
      el.src = img.src;
      brand.prepend(el);
      brand.classList.add("has-logo");
    };
    img.onerror = () => {
      const t = $("brand-text");
      if (t) { t.hidden = false; if (!t.textContent.trim()) t.textContent = "ESOGU"; }
    };
    img.src = "assets/esoguLogo.png";
  }

  window.addEventListener("hashchange", () => apply(false));
  function boot() {
    initDrawer(); initAnchors(); initLogo(); apply(true);
    window.Router = { go: (r) => { location.hash = r === "panel" ? "#/panel" : "#/"; }, current: () => current };
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
