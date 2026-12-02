# ui-design handoff — 15:40
Status: done
Done: supplementary/web/static/index.html and style.css (contract at the top of style.css, full text below).
Summary: cream+navy theme (dark variant kept via #theme-btn), Nunito (Google Fonts link), centred logo navbar (2+2 links),
navy fixed sidebar (drawer under 900px), 4 pages (home, panel, about, contact), toasts, animations (all off under
prefers-reduced-motion), phone layout, print styles. All ids of the old page kept. No img, no data: images, no emojis.
Claim: every id of the old index.html is kept; new ids are only additions.
Evidence: python check: every id used by app.js via $("...") exists once in index.html; no duplicate ids; braces balanced;
  grep -c for image tags and data:image\|data:image' index.html -> 0; no emoji characters in index.html/style.css.
Open questions for the member: none.
Decisions taken: (M40 brief) cream + navy, Nunito, centred logo navbar, navy sidebar, hash routing, toasts.
Next: on request from ui-logic or ui-review, add ids/classes. Note: the contract's `#main-nav` is the grid (nav groups +
  #brand); `#sidebar-toggle` sits in `.topbar-in` before it. Home page links use data-route too (`#go-panel`).

## DOM CONTRACT v1 (ui-design -> ui-logic)

Global
- `<html data-theme="light|dark">` optional. `#theme-btn` (in the sidebar footer) cycles Sistem/Açık/Koyu exactly as
  before (label "Tema: ..."); the inline head script in index.html applies the saved theme before paint.
- `<body data-route="home|panel|about|contact">`: JS sets it on every route change (CSS shows the panel quick
  anchors only for `panel`).

Navigation (hash routing: `#/`, `#/panel`, `#/hakkinda`, `#/iletisim`; unknown hash = home)
- `#topbar` contains `nav#main-nav` with four `a.nav-link[data-route]`: `home` href `#/`, `panel` href `#/panel`,
  `about` href `#/hakkinda`, `contact` href `#/iletisim`.
- `#sidebar` contains four `a.side-link[data-route]` with the same data-route values and hrefs.
- Active link rule (both groups): JS adds class `is-active` and `aria-current="page"` to the active link and removes
  both from the others.
- `#sidebar-toggle`: button, shown on phones only, has `aria-expanded` and `aria-controls="sidebar"`. JS toggles
  class `is-open` on `#sidebar` and updates `aria-expanded`. `#sidebar-backdrop` (div after `#sidebar`, shown by
  CSS when `#sidebar.is-open`): JS click closes the drawer. JS also closes it on Esc and on any link click.
- `#side-anchors`: `a.side-anchor[data-anchor][href="#/panel"]`, visible only when `body[data-route=panel]`.
  data-anchor values: `form-card`, `sec-scenarios`, `sec-weekly`, `sec-notplaced`. JS click: preventDefault, go to
  the panel route, `scrollIntoView` the element with that id; if it does not exist (no result yet) scroll to
  `#results`.

Brand (logo slot)
- `a#brand` (href `#/`) contains `span#brand-text` ("ESOGU" wordmark). JS loads `assets/esoguLogo.png` with
  `new Image()`; on success it creates `img#brand-logo` (alt "ESOGU"), prepends it to `#brand` and adds class
  `has-logo` to `#brand` (CSS hides `#brand-text`). On failure it does nothing.

Pages
- `main#main` (tabindex -1) contains `section.page#page-home`, `#page-panel`, `#page-about`, `#page-contact`.
  JS shows the active page by removing the `hidden` attribute and sets `hidden` on the other three (the page
  fade-in animation runs by itself when `hidden` is removed). After a route change JS may scroll to top and
  focus `#main`.
- Home: `a#go-panel.btn.primary.big[data-route=panel]` (href `#/panel`), no JS needed besides routing.
  Any `a[data-route]` outside the nav groups is a plain hash link; the router may ignore it.

Panel page (`#page-panel`), ids unchanged from the old page
- `#source-info` (text in the panel header: "Kaynak: ... · Okundu: ..."), `#load-error` (div.msg.error, hidden),
  `#source-url`, `#reload-btn`, `#err-url`, `#loaded-at`.
- `#form-card` (section.card) > `form#form` with: `#year`, `#curriculum`, `#objective` (radios, name `objective`),
  `#busy-rows`, `#err-busy`, `#busy-add`, `#electives`, `#err-electives`, `#c-want` `#p-want`, `#c-retakes`
  `#p-retakes`, `details#advanced` (`#gpa`, `#err-gpa`, `#c-passed` `#p-passed`, `#c-avoid` `#p-avoid`),
  `#err-courses`, `#form-errors`, `button#solve-btn` (type submit).
- `#results` (aria-live polite) > `#placeholder` (card), `#result-body` (hidden until a result).
- New optional ids JS may put inside the rendered result for the sidebar anchors: `#sec-scenarios` (the sticky
  summary + tabs block), `#sec-weekly` (the "Haftalık program" h3), `#sec-notplaced` (the "Yerleştirilemeyenler"
  h3). CSS already gives every `[id]` a `scroll-margin-top`.
- Theme: `#theme-btn` (button.btn.small), in `#sidebar` footer.
- `#footer` (footer text).

Result markup (JS-rendered): all old classes are styled again with the same meaning: `.msg.error|warn|note`,
`.card`, `.sticky-summary`, `.summary`, `.badge.ok|bad`, `.stat`, `.bar(.over) > i`, `.tabs`, `.tab[aria-selected]`,
`.panel#scenario-panel`, `.diff`, `.cards`, `.course-card` (+ `.card-color-bar .card-main .c-code .c-name .c-sube
.c-meta .tag .tag-retake .c-time-container .c-time .c-room-container .c-room`), `.legend-bar`, `.scroll`, `table`,
`.grid .class-header .hours .time-label .col .block`, `.dl`, `.empty`, `.sr`, `.skeleton .sk .sk-line(.wide)
.sk-cards .sk-card .sk-grid`, `.no-print`, `.err`, `.hint`, `.sub`, `.count`, `.picker .picker-list`, `.busy-row`,
`.elective`, `.x`. Additions: class `slide-next` / `slide-prev` on `#scenario-panel` makes the scenario tab switch
slide from the right / left (optional; plain `.fade` still works).

Toasts
- `#toast-region` (fixed bottom-right container, aria-live polite, always in the DOM). JS appends:
  ```
  <div class="toast toast-success|toast-error|toast-info" role="status|alert">
    <span class="toast-icon" aria-hidden="true"></span>
    <div class="toast-body"><strong class="toast-title">Başlık</strong>
      <span class="toast-text">neden / açıklama</span>
      <ul class="toast-list"><li>...</li></ul></div>        (title, text and list are all optional)
    <button type="button" class="toast-close" aria-label="Kapat">×</button>
  </div>
  ```
  Same structure for all kinds; CSS does the rest: success shows a check mark in `.toast-icon` (pops in); error hides
  the icon and moves the `.toast-close` "×" to the left of the reason (red rectangle). Appear animation is automatic
  on insert. To remove: add class `is-leaving`, then remove the node after ~250 ms (or on `animationend`).
  Suggested lifetimes: success ~2000 ms, error ~5000 ms, dismiss on `.toast-close` click.

Print: the topbar, sidebar, form card, tabs, buttons, `.no-print` are hidden by CSS; only the active scenario prints.
