"use strict";
// Toasts (bottom-right, aria-live). Never window.alert. Text is set with textContent only.
// Window.Toast.success(title, text?), Toast.error(title, details?, text?), Toast.info(...)
(function () {
  function region() {
    let r = document.getElementById("toast-region");
    if (!r) {
      r = document.createElement("div");
      r.id = "toast-region";
      document.body.append(r);
    }
    r.setAttribute("aria-live", "polite");
    return r;
  }
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function dismiss(t) {
    if (t._gone) return;
    t._gone = true;
    clearTimeout(t._timer);
    t.classList.add("is-leaving");
    const done = () => { if (t.parentNode) t.remove(); };
    t.addEventListener("animationend", done, { once: true });
    setTimeout(done, 300);
  }
  function show(kind, title, text, list, ms) {
    const r = region();
    const t = el("div", "toast toast-" + kind);
    t.setAttribute("role", kind === "error" ? "alert" : "status");
    const icon = el("span", "toast-icon");
    icon.setAttribute("aria-hidden", "true");
    const body = el("div", "toast-body");
    if (title) body.append(el("strong", "toast-title", title));
    if (text) body.append(document.createTextNode(" "), el("span", "toast-text", text));
    const items = (list || []).filter(Boolean);
    if (items.length) {
      const ul = el("ul", "toast-list");
      items.forEach((x) => ul.append(el("li", "", String(x))));
      body.append(ul);
    }
    const close = el("button", "toast-close", "×");
    close.type = "button";
    close.setAttribute("aria-label", "Kapat");
    close.addEventListener("click", () => dismiss(t));
    t.append(icon, body, close);
    if (kind === "error") t.addEventListener("click", () => dismiss(t));
    r.append(t);
    while (r.children.length > 4) r.firstChild.remove();
    t._timer = setTimeout(() => dismiss(t), ms);
    return t;
  }
  window.Toast = {
    success: (title, text) => show("success", title, text, null, 2000),
    info: (title, text) => show("info", title, text, null, 2500),
    error: (title, list, text) => show("error", title, text, list, 5000),
  };
})();
