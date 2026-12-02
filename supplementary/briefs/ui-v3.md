# UI v3 — redesign by member B's agents (M40, 2026-12-02 ~15:15). Owner of web/static/ now: M40 / chief-b.
Keep every feature of the current page (link field + Yükle, form, objectives, busy times, electives, wanted,
retakes, advanced, scenario tabs, verdict, course table, weekly grid, not placed, notes, warnings, JSON downloads,
print) and API v1.2 (supplementary/web/API.md). Plain HTML/CSS/JS, no frameworks, no build step.

## Look (M40)
- Theme: cream + navy. Cream background (#FBF7EF / surfaces #FFFDF8), navy (#1B2A4A primary, #24365E hover),
  soft borders (#E9E1D2), muted text (#5B6475). Calm, friendly, low eye strain.
- Font: a softer rounded font: "Nunito" from Google Fonts (fallback system-ui, sans-serif). Rounded corners:
  cards 16px, buttons 12px (pill style allowed for small buttons), inputs 10px.
- Top navbar: logo in the exact centre; two links left ("ANA SAYFA", "PANEL"), two right ("HAKKINDA",
  "İLETİŞİM"); small font (12-13px), uppercase, letter-spacing ~0.08em; active link underlined.
- Logo: an image element #brand-logo (src assets/esoguLogo.png, alt "ESOGU") ONLY via JS after a successful load test;
  if the file is missing, show the text wordmark "ESOGU" (navy, bold, letter-spaced). The PNG is git-ignored
  and never in the zip (the zip may hold no images); index.html must contain NO image tag and no data: images.
- Left side: a navy sidebar panel (fixed, ~240px; collapses to a top drawer on phones) with section links
  (Ana Sayfa, Panel, Hakkında, İletişim) and, on the Panel page, quick anchors (Tercihler, Haftalık program,
  Senaryolar, Yerleştirilemeyenler).
- Pages (hash routing, no reload): #/ (home: short welcome, 3 steps "Linki yükle - Tercihlerini gir - Programını
  al", a big "Panele git" button), #/panel (the app), #/hakkinda (what it does: live page, validator, scenarios;
  pair10_teamCluster; no personal names), #/iletisim (course and team: "pair10_teamCluster", no names, no emails).
- Toasts bottom-right (never window.alert): success = navy/cream card with a check mark that pops in and fades
  after ~2 s; error = red rectangle, a left-aligned "×" and the reason next to it, stays ~5 s, dismissible.
  Use for: page loaded, plan ready (valid), validator invalid, 400 details summary, 503.
- Simple animations: fade/slide-in of cards, scenario tab switch slide, button press scale, skeleton while
  solving; respect prefers-reduced-motion. No emojis.

## Split (to avoid edit conflicts)
- ui-design (Sonnet 5.5 high): index.html + style.css (layout, navbar, sidebar, pages, theme, animations, toasts'
  CSS). Publishes the DOM contract (ids/classes) at the top of style.css as a comment block first.
- ui-logic (Sonnet 5.5 medium): app.js (+ new router.js, toast.js): routing, toasts, logo loader, wiring the
  existing app logic to the new DOM. Reads ui-design's DOM contract; may ask ui-design to add ids via the
  handoff file supplementary/handoffs/ui-design.md.
- ui-review (Opus 5.5 medium): after both report, reviews: every feature still works against the server (run it
  on port 8021), no image tags / data: images/emojis in static files, accessibility basics, phone layout; writes
  findings to supplementary/handoffs/ui-review.md for chief-b.
