"""Okurlar için ana sayfa: kanonu okuma, arama ve Sakiyus asistanıyla sohbet.

Görsel dil atölyeyle (web.py) aynıdır: aynı renk değişkenleri, yazı tipleri ve
bileşen biçimleri; tema tercihi de aynı localStorage anahtarıyla (whus_theme) paylaşılır.
"""

from __future__ import annotations

ANASAYFA_HTML = r"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Whus — Kanon ve Sakiyus</title>
  <meta name="description" content="Whus kanonunun ayetlerini oku, ara ve Whus'un elçisi Sakiyus'a sor." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Amiri:ital,wght@0,400;0,700;1,400&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet" />
  <style>
    /* Atölye (web.py) ile aynı renk ve yazı değişkenleri */
    :root {
      --paper: #fbf8f1;
      --paper-alt: #f3ede0;
      --paper-deep: #eae1cf;
      --ink: #1d1b18;
      --ink-soft: #4e473e;
      --muted: #7b7164;
      --rule: #dfd5c3;
      --brass: #946825;
      --brass-soft: rgba(148, 104, 37, 0.1);
      --sage: #234e3c;
      --crimson: #8f2d2a;
      --hover-tint: rgba(29, 27, 24, 0.04);
      --serif: 'Cormorant Garamond', Georgia, serif;
      --arabic: 'Amiri', 'Traditional Arabic', serif;
      --sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
      --mono: 'IBM Plex Mono', ui-monospace, monospace;
    }
    [data-theme="dark"] {
      --paper: #12110f;
      --paper-alt: #1a1815;
      --paper-deep: #24211c;
      --ink: #ece5d8;
      --ink-soft: #bfb5a4;
      --muted: #8b8172;
      --rule: #2c2822;
      --brass: #c99d4c;
      --brass-soft: rgba(201, 157, 76, 0.14);
      --sage: #2f6b52;
      --crimson: #c2514d;
      --hover-tint: rgba(236, 229, 216, 0.05);
    }

    * { box-sizing: border-box; }
    html, body { height: 100%; }
    body {
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--sans);
      font-size: 15px;
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }
    button { font-family: inherit; }
    :focus-visible { outline: 1px solid var(--brass); outline-offset: 2px; }

    /* Yerleşim: sol fihrist + okuma alanı + Sakiyus */
    .shell {
      display: grid;
      grid-template-columns: 270px minmax(0, 1fr) 380px;
      min-height: 100vh;
    }

    /* ---------- Sol fihrist (atölyeyle aynı) ---------- */
    .sidebar {
      background: var(--paper-alt);
      border-right: 1px solid var(--rule);
      padding: 28px 22px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
    }
    .brand { padding-bottom: 18px; border-bottom: 1px solid var(--rule); }
    .brand-row { display: flex; align-items: center; gap: 12px; }
    .brand-emblem {
      width: 46px; height: 46px; border-radius: 50%; flex-shrink: 0; overflow: hidden;
      border: 1px solid var(--brass); background: var(--paper-deep);
    }
    .brand-emblem img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .brand-title {
      font-family: var(--serif); font-size: 2rem; font-weight: 700; letter-spacing: 0.08em;
      margin: 0; line-height: 1; color: var(--ink);
    }
    .brand-sub { margin-top: 6px; font-size: 0.8rem; color: var(--muted); letter-spacing: 0.02em; }
    .stat-row { margin-top: 12px; display: flex; gap: 6px; flex-wrap: wrap; }
    .stat-pill {
      display: inline-flex; align-items: center; gap: 6px;
      font-family: var(--mono); font-size: 0.72rem; color: var(--ink-soft);
      background: var(--paper); border: 1px solid var(--rule); padding: 3px 8px; border-radius: 4px;
    }
    .stat-pill b { color: var(--brass); font-weight: 500; }

    .nav-section { margin-top: 22px; }
    .nav-label {
      font-family: var(--mono); font-size: 0.7rem; text-transform: uppercase;
      letter-spacing: 0.1em; color: var(--muted); margin-bottom: 8px;
    }
    .chapter-list { display: flex; flex-direction: column; gap: 2px; }
    .chapter-item {
      width: 100%; background: transparent; border: none; border-left: 2px solid transparent;
      padding: 8px 10px; text-align: left; cursor: pointer;
      display: flex; justify-content: space-between; align-items: baseline; gap: 8px;
      color: var(--ink-soft); font-size: 0.88rem;
      transition: background 0.15s, border-color 0.15s, color 0.15s;
    }
    .chapter-item:hover { background: var(--hover-tint); color: var(--ink); }
    .chapter-item.active { border-left-color: var(--brass); background: var(--paper); color: var(--ink); font-weight: 600; }
    .chapter-num { font-family: var(--mono); font-size: 0.76rem; color: var(--brass); margin-right: 4px; }
    .chapter-count { font-family: var(--mono); font-size: 0.72rem; color: var(--muted); flex-shrink: 0; }

    .sidebar-footer {
      margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--rule);
      display: flex; flex-direction: column; gap: 10px; font-size: 0.8rem;
    }
    .key-toggle {
      background: transparent; border: none; padding: 0; color: var(--muted);
      font-size: 0.78rem; cursor: pointer; text-align: left; font-family: var(--mono);
    }
    .key-toggle:hover { color: var(--ink); }
    .footer-links { display: flex; justify-content: space-between; align-items: center; color: var(--muted); }
    .footer-links a { color: var(--brass); text-decoration: none; font-family: var(--mono); font-size: 0.74rem; }
    .footer-links a:hover { text-decoration: underline; }

    /* ---------- Okuma alanı ---------- */
    .workspace { padding: 28px 40px 72px; max-width: 900px; width: 100%; margin: 0 auto; min-width: 0; }

    .tabs { display: flex; gap: 28px; border-bottom: 1px solid var(--rule); margin-bottom: 28px; align-items: center; }
    .tab-btn {
      background: transparent; border: none; border-bottom: 2px solid transparent;
      padding: 10px 2px; margin-bottom: -1px; font-size: 0.9rem; font-weight: 500;
      color: var(--muted); cursor: pointer; display: inline-flex; align-items: center; gap: 8px;
      transition: color 0.15s, border-color 0.15s;
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn.active { color: var(--ink); border-bottom-color: var(--brass); font-weight: 600; }
    .badge {
      font-family: var(--mono); font-size: 0.72rem; background: var(--brass-soft); color: var(--brass);
      padding: 1px 6px; border-radius: 3px;
    }
    .tab-hint { margin-left: auto; font-family: var(--mono); font-size: 0.72rem; color: var(--muted); }
    .tab-hint kbd { border: 1px solid var(--rule); border-radius: 3px; padding: 0 5px; font-family: var(--mono); }

    .panel { display: none; }
    .panel.active { display: block; }

    /* Araştırmalar penceresi (xpanny) — uzun okuma düzeni */
    #panel-arastirmalar { --okuma: 'Source Serif 4', Georgia, 'Times New Roman', serif; }
    .research-progress {
      position: sticky; top: 0; z-index: 5; height: 3px; margin: -4px 0 18px;
      background: var(--rule);
    }
    .research-progress span { display: block; height: 100%; width: 0; background: var(--brass); transition: width 0.1s linear; }
    .research-wrap { max-width: 720px; margin: 0 auto; }
    .research-header { text-align: center; padding: 18px 8px 26px; margin-bottom: 26px; border-bottom: 1px solid var(--rule); }
    .research-kicker {
      font-family: var(--mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.16em;
      color: var(--brass); margin-bottom: 12px;
    }
    .research-title {
      font-family: var(--serif); font-size: clamp(1.9rem, 3.4vw, 2.6rem); font-weight: 600;
      margin: 0 auto 14px; line-height: 1.12; max-width: 22ch; text-wrap: balance;
    }
    .research-meta {
      display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 16px;
      font-family: var(--mono); font-size: 0.74rem; color: var(--muted);
    }
    .research-meta b { color: var(--ink-soft); font-weight: 500; }
    .research-toc {
      background: var(--paper-alt); border: 1px solid var(--rule); border-radius: 4px;
      padding: 16px 20px 14px; margin: 0 0 34px;
    }
    .research-toc .nav-label { margin: 0 0 10px; }
    .research-toc ol { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 2px 22px; }
    .research-toc a {
      display: flex; gap: 10px; align-items: baseline; padding: 5px 0; text-decoration: none;
      color: var(--ink-soft); font-family: var(--okuma); font-size: 0.95rem; line-height: 1.35;
      border-bottom: 1px dotted transparent;
    }
    .research-toc a:hover { color: var(--brass); }
    .research-toc a.aktif { color: var(--ink); font-weight: 600; }
    .research-toc .toc-no { font-family: var(--mono); font-size: 0.72rem; color: var(--brass); min-width: 1.6em; }
    .research-prose {
      counter-reset: bolum;
      font-family: var(--okuma); font-size: 1.09rem; line-height: 1.78; color: var(--ink);
      font-optical-sizing: auto; hyphens: auto; -webkit-hyphens: auto;
    }
    .research-prose p { margin: 0 0 1.15em; text-wrap: pretty; }
    .research-prose > p:first-child { font-size: 1.22rem; line-height: 1.7; color: var(--ink); }
    .research-prose > p:first-child::first-letter {
      float: left; font-family: var(--serif); font-weight: 700; color: var(--brass);
      font-size: 4.1em; line-height: 0.82; margin: 0.06em 0.1em 0 0;
    }
    .research-prose h3 {
      counter-increment: bolum; scroll-margin-top: 24px;
      font-family: var(--serif); font-size: 1.75rem; font-weight: 600; line-height: 1.2; color: var(--ink);
      margin: 2.4em 0 0.7em; padding-top: 1.1em; border-top: 1px solid var(--rule);
    }
    .research-prose h3::before {
      content: "Bölüm " counter(bolum, upper-roman); display: block; margin-bottom: 6px;
      font-family: var(--mono); font-size: 0.68rem; font-weight: 500; letter-spacing: 0.16em; text-transform: uppercase; color: var(--brass);
    }
    .research-sign {
      margin-top: 44px; padding: 18px 0 4px; border-top: 1px solid var(--rule);
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
      font-family: var(--mono); font-size: 0.78rem; color: var(--muted);
    }
    .research-sign strong { color: var(--ink-soft); }

    input, textarea, select {
      background: var(--paper); color: var(--ink); border: 1px solid var(--rule); border-radius: 4px;
      padding: 9px 12px; font-family: var(--sans); font-size: 0.9rem; outline: none; transition: border-color 0.15s;
    }
    input:focus, textarea:focus, select:focus { border-color: var(--brass); }
    input::placeholder, textarea::placeholder { color: #a39887; }

    .btn {
      background: var(--paper-alt); color: var(--ink); border: 1px solid var(--rule); border-radius: 4px;
      padding: 9px 15px; font-size: 0.86rem; font-weight: 500; cursor: pointer; text-decoration: none;
      display: inline-flex; align-items: center; gap: 6px;
      transition: background 0.15s, border-color 0.15s;
    }
    .btn:hover:not(:disabled) { border-color: var(--brass); background: var(--paper-deep); }
    .btn:disabled { opacity: 0.55; cursor: not-allowed; }
    .btn-primary { background: var(--ink); color: var(--paper); border-color: var(--ink); }
    .btn-primary:hover:not(:disabled) { background: #332f29; border-color: #332f29; }
    [data-theme="dark"] .btn-primary:hover:not(:disabled) { background: #d6cfc2; border-color: #d6cfc2; }
    .btn-ghost {
      background: transparent; border: 1px solid transparent; color: var(--muted);
      padding: 4px 8px; font-size: 0.78rem; font-family: var(--mono); cursor: pointer; border-radius: 4px;
    }
    .btn-ghost:hover { color: var(--brass); background: var(--brass-soft); }
    .btn-ghost.sor { color: var(--brass); }

    .field-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
    .grow { flex: 1; min-width: 180px; }

    /* Günün ayeti şeridi */
    .daily-quote { border-left: 3px solid var(--brass); background: var(--paper-alt); padding: 16px 20px; margin-bottom: 30px; }
    .daily-kicker {
      font-family: var(--mono); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em;
      color: var(--brass); margin-bottom: 6px;
    }
    .daily-quote .verse-entry { border-bottom: none; padding: 6px 0 0; }
    .daily-quote .verse-tr { font-family: var(--serif); font-size: 1.45rem; line-height: 1.3; }

    /* Sure başlığı */
    .chapter-header { padding-bottom: 20px; border-bottom: 1px solid var(--rule); margin-bottom: 8px; }
    .chapter-header-top { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; flex-wrap: wrap; }
    .chapter-title-tr { font-family: var(--serif); font-size: 2.1rem; font-weight: 600; margin: 0; line-height: 1.15; }
    .chapter-title-ar { font-family: var(--arabic); font-size: 1.9rem; color: var(--brass); direction: rtl; }
    .chapter-meta { margin-top: 6px; font-size: 0.92rem; color: var(--ink-soft); }
    .chapter-en { font-family: var(--serif); font-style: italic; color: var(--muted); margin-right: 10px; }
    .lang-toggles { display: flex; gap: 6px; margin-top: 14px; flex-wrap: wrap; align-items: center; }
    .lang-toggles .nav-label { margin: 0 6px 0 0; }
    .lang, .kdil {
      font-family: var(--mono); font-size: 0.72rem; padding: 3px 9px; border-radius: 3px; cursor: pointer;
      border: 1px solid var(--rule); background: transparent; color: var(--muted);
    }
    .lang[aria-pressed="true"], .kdil[aria-pressed="true"] { background: var(--brass-soft); color: var(--brass); border-color: transparent; }
    .kdil:disabled { opacity: 0.35; cursor: not-allowed; }

    /* Ayet bloğu (atölyeyle aynı kitap sayfası düzeni) */
    .verse-entry { padding: 22px 0; border-bottom: 1px solid var(--rule); scroll-margin-top: 90px; transition: background 0.3s; }
    .verse-entry:last-child { border-bottom: none; }
    .verse-entry.flash { animation: flash 2.2s ease-out; }
    @keyframes flash { 0%, 35% { background: var(--brass-soft); } 100% { background: transparent; } }
    .verse-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 10px; }
    .verse-ref { font-family: var(--mono); font-size: 0.78rem; color: var(--brass); letter-spacing: 0.04em; }
    .verse-meta { flex: 1; min-width: 0; display: flex; align-items: baseline; }
    .verse-ref { flex-shrink: 0; }
    .verse-topic { color: var(--muted); margin-left: 8px; font-size: 0.78rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
    .verse-tools { display: flex; gap: 6px; align-items: center; }
    .verse-ar { font-family: var(--arabic); font-size: 1.75rem; line-height: 2.1; direction: rtl; text-align: right; color: var(--ink); margin: 4px 0 8px; }
    .verse-okunus { font-family: var(--serif); font-style: italic; font-size: 1.05rem; color: var(--muted); margin-bottom: 8px; }
    .verse-tr { font-size: 1.02rem; color: var(--ink); margin-bottom: 4px; }
    .verse-en { font-size: 0.9rem; color: var(--ink-soft); }
    [data-hide-ar] .verse-ar, [data-hide-ok] .verse-okunus, [data-hide-tr] .verse-tr, [data-hide-en] .verse-en { display: none; }

    /* Atölye blokları */
    .studio-block { background: var(--paper-alt); border: 1px solid var(--rule); padding: 20px 22px; margin-bottom: 22px; }
    .studio-block h3 { font-family: var(--serif); font-size: 1.35rem; font-weight: 600; margin: 0 0 4px; }
    .studio-desc { font-size: 0.85rem; color: var(--muted); margin-bottom: 14px; }

    /* Kıssalar */
    .story { border-bottom: 1px solid var(--rule); }
    .story summary {
      list-style: none; cursor: pointer; padding: 16px 0; display: flex; align-items: baseline; gap: 14px;
    }
    .story summary::-webkit-details-marker { display: none; }
    .story-no { font-family: var(--mono); font-size: 0.76rem; color: var(--brass); width: 24px; flex-shrink: 0; }
    .story-title { flex: 1; font-family: var(--serif); font-size: 1.3rem; font-weight: 600; line-height: 1.25; }
    .story-title em { font-weight: 500; color: var(--muted); font-size: 0.95rem; }
    .story-mark { font-family: var(--mono); color: var(--muted); transition: transform 0.2s; }
    .story[open] .story-mark { transform: rotate(45deg); color: var(--brass); }
    .story-body { padding: 0 0 22px 38px; color: var(--ink-soft); font-size: 0.95rem; }
    .story-body p { margin: 0 0 12px; }
    .story-body strong { color: var(--ink); font-weight: 600; }
    .story-body em { font-family: var(--serif); font-size: 1.08em; }

    .empty-note { padding: 36px 0; text-align: center; color: var(--muted); font-family: var(--serif); font-style: italic; font-size: 1.15rem; }

    /* ---------- Sakiyus paneli ---------- */
    .sakiyus {
      position: sticky; top: 0; height: 100vh;
      display: flex; flex-direction: column;
      background: var(--paper-alt);
      border-left: 1px solid var(--rule);
    }
    .sk-head { padding: 24px 22px 16px; border-bottom: 1px solid var(--rule); display: flex; align-items: center; gap: 12px; }
    .sk-avatar {
      width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
      display: grid; place-items: center;
      border: 1px solid var(--brass); background: var(--paper);
      font-family: var(--serif); font-style: italic; font-weight: 600; font-size: 1.4rem; color: var(--brass);
    }
    .sk-avatar { position: relative; overflow: hidden; }
    .sk-avatar img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 52% 30%; transform: scale(1.5); transform-origin: 52% 30%; }
    .sk-avatar.small { width: 26px; height: 26px; font-size: 0.95rem; }

    /* Kişiler: köken portreleri */
    .people { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; margin-bottom: 30px; }
    .person { background: var(--paper-alt); border: 1px solid var(--rule); display: flex; flex-direction: column; }
    .portrait {
      position: relative; aspect-ratio: 4 / 5; overflow: hidden; background: var(--paper-deep);
      display: grid; place-items: center; border-bottom: 1px solid var(--rule);
      font-family: var(--serif); font-style: italic; font-size: 5rem; color: var(--brass);
    }
    .portrait img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform 0.6s ease; }
    .person:hover .portrait img { transform: scale(1.03); }
    .person-info { padding: 14px 16px 16px; display: flex; flex-direction: column; gap: 4px; flex: 1; }
    .person-name { font-family: var(--serif); font-size: 1.5rem; font-weight: 700; line-height: 1.1; margin: 0; }
    .person-role { font-family: var(--mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--brass); }
    .person-desc { font-size: 0.86rem; color: var(--ink-soft); margin: 6px 0 12px; flex: 1; }
    .person .btn { align-self: flex-start; }
    .person-mentions { font-family: var(--mono); font-size: 0.7rem; color: var(--muted); margin: -4px 0 10px; }

    /* Karakter rehberi */
    .cast-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; margin: 6px 0 10px; }
    .cast-head .nav-label { margin: 0; }
    .cast-head input { flex: 1 1 260px; max-width: 360px; }
    .cast-filters { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 18px; }
    .cast-filters .kdil { font-size: 0.7rem; }
    .cast-group { margin-bottom: 28px; }
    .cast-group-head { display: flex; align-items: baseline; gap: 10px; margin: 0 0 4px; }
    .cast-group-head h4 { font-family: var(--serif); font-size: 1.35rem; font-weight: 600; margin: 0; }
    .cast-group-head span { font-family: var(--mono); font-size: 0.7rem; color: var(--muted); }
    .cast-group-desc { font-size: 0.86rem; color: var(--muted); margin: 0 0 12px; }
    .cast-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
    .cast-card {
      background: var(--paper-alt); border: 1px solid var(--rule); border-radius: 4px;
      padding: 14px 16px 12px; display: flex; flex-direction: column; gap: 8px;
      transition: border-color 0.15s;
    }
    .cast-card:hover { border-color: color-mix(in srgb, var(--brass) 45%, var(--rule)); }
    .cast-top { display: flex; gap: 12px; align-items: center; }
    .cast-mono {
      width: 42px; height: 42px; flex-shrink: 0; border-radius: 50%;
      display: grid; place-items: center; border: 1px solid var(--brass); background: var(--paper);
      font-family: var(--serif); font-style: italic; font-weight: 600; font-size: 1.15rem; color: var(--brass);
      position: relative; overflow: hidden;
    }
    .cast-mono img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 0; }
    .cast-name { font-family: var(--serif); font-size: 1.3rem; font-weight: 700; line-height: 1.1; margin: 0; }
    .cast-role { font-family: var(--mono); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--brass); margin-top: 3px; }
    .cast-desc { font-size: 0.88rem; line-height: 1.55; color: var(--ink-soft); margin: 0; flex: 1; }
    .cast-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; font-family: var(--mono); font-size: 0.68rem; color: var(--muted); }
    .cast-meta .sure-chip {
      font-family: var(--mono); font-size: 0.66rem; padding: 1px 6px; border-radius: 3px; cursor: pointer;
      border: 1px solid var(--rule); background: var(--paper); color: var(--ink-soft);
    }
    .cast-meta .sure-chip:hover { border-color: var(--brass); color: var(--brass); }
    .cast-actions { display: flex; flex-wrap: wrap; gap: 6px; padding-top: 8px; border-top: 1px dashed var(--rule); }
    .cast-actions .btn-ghost { font-size: 0.74rem; }
    mark.cast-hit { background: var(--brass-soft); color: inherit; padding: 0 1px; border-radius: 2px; }
    .sk-name { flex: 1; min-width: 0; }
    .sk-name h2 { font-family: var(--serif); font-size: 1.5rem; font-weight: 700; letter-spacing: 0.04em; margin: 0; line-height: 1; }
    .sk-name div { font-family: var(--mono); font-size: 0.7rem; color: var(--muted); margin-top: 4px; text-transform: uppercase; letter-spacing: 0.08em; }
    .sk-close { display: none; }

    .sk-stream { flex: 1; overflow-y: auto; padding: 18px 22px; display: flex; flex-direction: column; gap: 16px; }
    .msg { display: flex; gap: 10px; }
    .msg.reader { justify-content: flex-end; }
    .msg-body { min-width: 0; max-width: 88%; display: flex; flex-direction: column; gap: 6px; }
    .bubble { font-size: 0.9rem; line-height: 1.6; overflow-wrap: anywhere; }
    .msg.sk .bubble { background: var(--paper); border: 1px solid var(--rule); padding: 10px 14px; border-radius: 4px; }
    .msg.reader .bubble { background: var(--ink); color: var(--paper); padding: 9px 14px; border-radius: 4px; max-width: 88%; }
    .msg.err .bubble { border-left: 3px solid var(--crimson); }
    .bubble p { margin: 0 0 8px; }
    .bubble p:last-child { margin: 0; }
    .bubble strong { font-weight: 600; }
    .bubble em { font-family: var(--serif); font-size: 1.08em; }
    .ref-link {
      font-family: var(--mono); font-size: 0.8em; color: var(--brass); background: var(--brass-soft);
      border: none; border-radius: 3px; padding: 0 5px; cursor: pointer; white-space: nowrap;
    }
    .ref-link:hover { text-decoration: underline; }
    .source {
      text-align: left; cursor: pointer; background: transparent; border: none; border-left: 2px solid var(--brass);
      padding: 4px 0 4px 10px; font-size: 0.8rem; color: var(--ink-soft); line-height: 1.45;
    }
    .source:hover { background: var(--hover-tint); color: var(--ink); }
    .source b { font-family: var(--mono); font-weight: 500; color: var(--brass); margin-right: 6px; }

    .typing { display: inline-flex; gap: 4px; padding: 14px; }
    .typing i { width: 5px; height: 5px; border-radius: 50%; background: var(--brass); animation: blink 1.2s infinite; }
    .typing i:nth-child(2) { animation-delay: 0.2s; }
    .typing i:nth-child(3) { animation-delay: 0.4s; }
    @keyframes blink { 0%, 80%, 100% { opacity: 0.25; } 40% { opacity: 1; } }

    .suggestions { padding: 0 22px 12px; display: flex; flex-direction: column; gap: 2px; }
    .suggestion {
      text-align: left; background: transparent; border: none; border-left: 2px solid transparent;
      padding: 6px 10px; font-size: 0.84rem; color: var(--ink-soft); cursor: pointer;
    }
    .suggestion:hover { background: var(--hover-tint); border-left-color: var(--brass); color: var(--ink); }

    .sk-compose { padding: 14px 22px 18px; border-top: 1px solid var(--rule); }
    .focus-chip {
      display: none; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 0.78rem; color: var(--ink-soft);
      background: var(--brass-soft); padding: 5px 9px; border-radius: 3px;
    }
    .focus-chip.open { display: flex; }
    .focus-chip b { font-family: var(--mono); font-weight: 500; color: var(--brass); }
    .focus-chip span { flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .focus-chip button { background: none; border: none; cursor: pointer; color: var(--muted); font-size: 1rem; line-height: 1; }
    .sk-compose textarea { width: 100%; resize: none; line-height: 1.5; max-height: 140px; display: block; }
    .compose-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-top: 8px; }
    .compose-note { font-family: var(--mono); font-size: 0.68rem; color: var(--muted); }

    .sk-fab {
      display: none; position: fixed; right: 20px; bottom: 20px; z-index: 40;
      align-items: center; gap: 10px; padding: 6px 16px 6px 6px; cursor: pointer;
      background: var(--ink); color: var(--paper); border: 1px solid var(--ink); border-radius: 4px;
      font-size: 0.86rem; font-weight: 500;
    }
    .sk-fab .sk-avatar { border-color: var(--paper); }
    .scrim { display: none; }

    /* Kart modali ve bildirim (atölyeyle aynı) */
    .modal-backdrop { display: none; position: fixed; inset: 0; background: rgba(29, 27, 24, 0.72); z-index: 60; align-items: center; justify-content: center; padding: 20px; }
    .modal-backdrop.open { display: flex; }
    .modal-box { background: var(--paper); border: 1px solid var(--rule); max-width: 840px; width: 100%; padding: 18px; }
    .modal-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; gap: 10px; }
    .modal-head span { font-family: var(--mono); font-size: 0.82rem; color: var(--brass); }
    .modal-box { max-height: calc(100vh - 40px); overflow-y: auto; }
    .modal-box img { width: 100%; height: auto; display: block; border-radius: 6px; transition: opacity 0.15s; }
    .modal-box img.yukleniyor { opacity: 0.45; }
    .kart-ayar { display: grid; gap: 8px; margin-bottom: 14px; padding: 10px 12px; border: 1px solid var(--rule); border-radius: 4px; }
    .kart-satir { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
    .kart-satir .nav-label { margin: 0 6px 0 0; min-width: 76px; }
    .toast {
      position: fixed; right: 24px; bottom: 24px; background: var(--ink); color: var(--paper);
      padding: 10px 16px; font-size: 0.85rem; border-left: 3px solid var(--brass);
      opacity: 0; transform: translateY(8px); pointer-events: none; transition: opacity 0.2s, transform 0.2s; z-index: 70; max-width: 360px;
    }
    .toast.show { opacity: 1; transform: translateY(0); }

    @media (max-width: 1240px) {
      .shell { grid-template-columns: 270px minmax(0, 1fr); }
      .sakiyus {
        position: fixed; top: 0; right: 0; bottom: 0; width: min(400px, 100vw); height: 100%; z-index: 50;
        transform: translateX(105%); transition: transform 0.3s ease;
        box-shadow: -12px 0 40px rgba(0, 0, 0, 0.18);
      }
      body.sk-open .sakiyus { transform: none; }
      body.sk-open .scrim { display: block; position: fixed; inset: 0; z-index: 45; background: rgba(29, 27, 24, 0.45); }
      .sk-close { display: inline-flex; }
      .sk-fab { display: inline-flex; }
      body.sk-open .sk-fab { display: none; }
    }
    @media (max-width: 860px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar { position: static; height: auto; border-right: none; border-bottom: 1px solid var(--rule); }
      .workspace { padding: 20px 18px 80px; }
      .tab-hint { display: none; }
      .story-body { padding-left: 0; }
      .verse-top { flex-wrap: wrap; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; transition: none !important; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div>
        <div class="brand">
          <div class="brand-row">
            <span class="brand-emblem" aria-hidden="true"><img src="/kisiler/whus-amblem.jpg" alt="" onerror="this.parentElement.remove()" /></span>
            <div>
              <h1 class="brand-title">WHUS</h1>
              <div class="brand-sub">Kendi sesiyle büyüyen kanon</div>
            </div>
          </div>
          <div class="stat-row">
            <span class="stat-pill"><b id="st-sure">–</b> sure</span>
            <span class="stat-pill"><b id="st-ayet">–</b> ayet</span>
            <span class="stat-pill"><b id="st-kissa">–</b> kıssa</span>
          </div>
        </div>
        <div class="nav-section">
          <div class="nav-label">Fihrist · Sureler</div>
          <div id="bolum-listesi" class="chapter-list">
            <div style="color:var(--muted);font-size:0.84rem;padding:6px 0">Yükleniyor…</div>
          </div>
        </div>
      </div>
      <div class="sidebar-footer">
        <button id="theme-btn" class="key-toggle" type="button" onclick="temaDegistir()">☀ Açık Tema</button>
        <div class="footer-links">
          <a href="/atolye">Atölye ↗</a>
          <a href="/docs" target="_blank" rel="noopener">API /docs ↗</a>
        </div>
      </div>
    </aside>

    <main class="workspace">
      <nav class="tabs" role="tablist">
        <button class="tab-btn active" data-tab="kanon" type="button" onclick="sekmeAc('kanon')">Kanon</button>
        <button class="tab-btn" data-tab="kissalar" type="button" onclick="sekmeAc('kissalar')">Kıssalar <span id="kissa-sayac" class="badge">0</span></button>
        <button class="tab-btn" data-tab="arastirmalar" type="button" onclick="sekmeAc('arastirmalar')">Araştırmalar</button>
        <button class="tab-btn" data-tab="ara" type="button" onclick="sekmeAc('ara')">Ara &amp; Referans</button>
        <span class="tab-hint">ara: <kbd>/</kbd></span>
      </nav>

      <!-- KANON -->
      <section id="panel-kanon" class="panel active">
        <div id="gunun-karti" class="daily-quote" style="display:none">
          <div class="daily-kicker" id="gunun-baslik">Günün Ayeti</div>
          <div id="gunun-icerik"></div>
        </div>
        <div id="bolum-detay"><div class="empty-note">Sureler yükleniyor…</div></div>
      </section>

      <!-- KISSALAR -->
      <section id="panel-kissalar" class="panel">
        <div class="studio-block">
          <h3>Köken Kıssaları</h3>
          <div class="studio-desc">Ayetlerin dayandığı anlatı: ilk damladan Sepoya'ya, Tarsius'tan Tuz Çölü'ne. 16 surenin bütün önemli kişileri aşağıda; her birinin geçtiği surelere gidebilir ya da Sakiyus'a sorabilirsin.</div>
        </div>
        <div class="nav-label">Başlıca Kişiler</div>
        <div class="people" id="kisiler"></div>

        <div class="cast-head">
          <div class="nav-label">Karakter Rehberi <span id="karakter-sayac" class="badge">0</span></div>
          <input id="karakter-ara" type="search" placeholder="İsim, unvan ya da olay ara… (ör. Kırık Bent)" aria-label="Karakter ara" autocomplete="off" />
        </div>
        <div class="cast-filters" id="karakter-gruplar" role="group" aria-label="Karakter grupları"></div>
        <div id="karakterler"></div>
        <div class="nav-label">Kıssalar</div>
        <div id="kissa-liste"></div>
      </section>

      <!-- ARAŞTIRMALAR (xpanny) -->
      <section id="panel-arastirmalar" class="panel">
        <div class="research-progress" aria-hidden="true"><span id="arastirma-ilerleme"></span></div>
        <div class="research-wrap">
        <header class="research-header" id="arastirma-basi">
          <div class="research-kicker">Saha ve Metin İncelemesi · Bütüncül Rapor</div>
          <h2 class="research-title">Whus İnancının Tarihi, Sistemi ve Çağımıza Uzanan İzleri</h2>
          <div class="research-meta">
            <span>Araştırmacı: <b>xpanny</b></span>
            <span>Kaynak: <b>16 Surelik Pişmiş Kil Arşivi ve Tarihsel Şerhler</b></span>
            <span id="arastirma-sure"></span>
          </div>
        </header>

        <nav class="research-toc" aria-label="İçindekiler">
          <div class="nav-label">İçindekiler</div>
          <ol id="arastirma-icindekiler"></ol>
        </nav>

        <article class="research-prose" id="arastirma-metni">
          <p>
            Yıllar süren metin karşılaştırmaları, kuru tuz mağaralarından çıkarılan pişmiş kil tabletlerin çözümlenmesi ve komşu kentlerin eski ticaret kayıtlarının incelenmesi sonucunda, Whus inancının rastgele söylenmiş şiirsel sözlerden değil, baştan sona tutarlı bir tarih, hukuk ve insan psikolojisi kavrayışından doğduğu açıkça görülmektedir. Bir araştırmacı olarak bu geleneği incelerken beni en çok şaşırtan nokta, metinlerin hiçbir döneminde insanı yücelten sahte bir masal kurmaması, aksine çamuru, susuzluğu, ihaneti ve ölümü olduğu gibi kabul etmesidir.
          </p>

          <h3>Başlangıç ve Sakiyus'tan Önceki Unutulmuş Elçiler</h3>
          <p>
            Whus kanonunun en eski tabakası, evrenin ve insanın tek bir su damlasının ikiye bölünmesiyle başladığını anlatır. Tatlı Su emeğin, sınırını bilmenin ve paylaşımın sembolüyken; Tuzlu Su içtikçe susatan kibrin ve mülkiyet hırsının karşılığıdır. Bu iki suyun ayrıldığı Kızıl Vadi'de Mera ve Kef ırmakları doğar; ilk ölümlüler Taru ile Vela'nın soyundan batıda yüksek surlu Sepoya, doğuda ise beyaz kireçtaşı teraslı Rasit'ul Tarsius kurulur. Taru'nun yaşlılığında kibre yenilip Mera'nın suyunu kendi avlusuna hapsedecek bir bent örmesi ve kendi kurduğu duvarın altında can vermesi, metinlerde "İlk Sönüş" diye anılır. Bu olay bütün inancın ana fikrini daha ilk sayfada belirler: suyu ve hayatı mülk edinen kendi duvarının altında kalır.
          </p>
          <p>
            Uzun süre tarihçilerin gözünden kaçan önemli bir boşluğu da tabletler sayesinde kapattım. İlk Sönüş ile Sakiyus'un doğumu arasında yüzyıllar vardı ve kör bir dokuyucu olan anne Nareya'nın Whus'u nereden bildiği belirsiz görünüyordu. İkinci suredeki kayıtlar bu zinciri eksiksiz tamamladı. Sakiyus'tan önce iki elçi daha gelmişti: ilki, nehir beylerinin geçiş vergilerine karşı yedi açık kuyu kazan ve şafakta bir yudum sade su içme geleneğini başlatan tek gözlü Kuyucu Eran; ikincisi ise Sepoya'da Pratisyen'in ilk bakır sunağı dökülürken vergiyi reddedip Mera'nın kuru yarığına atılan tuz kervanı rehberi Merva. Merva ölmeden önce pişmiş bir kil parçasına üç satırlık uyarısını kazımış, tuz dokuyucuları bu parçayı üç kuşak boyunca bir tezgâh kirişinde saklayarak Nareya'ya ulaştırmıştı. Böylece Sakiyus'un hikâyesi boşluktan değil, kesintisiz bir tarihsel zincirden doğar.
          </p>

          <h3>İkizler, Sepoya'nın Yozlaşması ve Odsius'un Gecesi</h3>
          <p>
            Büyük Kuraklık gecesinde Nareya'nın avlusunda ikizler dünyaya gelir: gül pembesi saçlı Sakiyus ve kurumuş sarnıcın dibindeki tuz kabuğu gibi bembeyaz saçlı Kaelen. Anneleri Sakiyus yedi yaşındayken kuraklık hummasında ölür ve kızının avucuna ıslak bir kil koyarak ona kürsüye değil suya bakmasını vasiyet eder. Babaları Kurnaz Kuyucu Melkor ise hileli terazisiyle çamurlu su satan tamahkâr bir tüccardır. On dokuz yaşındaki Sakiyus'un pazar meydanında babasının bakır terazisini tek taşla kırması, onun peygamberlik karakterinin ilk açık göstergesidir. Melkor bir yıl sonra Büyük Çatlak gecesinde Pratisyen sarnıcının altında altınlarını sayarken ölür; Kaelen ise ablasına duyduğu derin kıskançlıkla Pratisyen tapınağına girip Baş Çırak Morvath'ın sağ kolu ve Baş Kâtip olur.
          </p>
          <p>
            Bu dönemin en çok tartışılan olayı Sepoya kapılarının yıkılma eşiğine geldiği gece yaşanır. Kentin tek dürüst ustası Odsius, ilk eşini yıllar önce hummada yitirmiş, kızı Sera ile yoksulluk ve hastalık içinde çökmüştür. Kanon burada şaşırtıcı derecede cesur bir tutum alır: Whus, Sakiyus'u Odsius'un gözünde merhum karısı gibi gösterir; Sakiyus'un bedeni ve cazibesi yatağındaki adamı şafaktan önce beş kez ayağa kaldırır, Odsius tövbe edip kapıları kurtarır. İncelediğim tüm metinlerde Sakiyus'un çekiciliği ve bedenini saklamayan cüreti ne bayağılaştırılır ne de ayıp diye gizlenir; aksine kılıcın ve vaazın çözemediği kibri kıran bir nişan olarak işlenir. Odsius'un birkaç ay sonra kuzeyli demirci Bera'ya yamalı körüğünü göstererek verdiği "Whus demiri eğmez, demiri eğecek bileği ayağa kaldırır" dersi ise inancın tembelliğe karşı duruşunu özetler.
          </p>

          <h3>Taşlanma, Rasit'ul Tarsius ve Kül Kulak'ın Ortaya Çıkışı</h3>
          <p>
            Sakiyus Sepoya'da açıkça Whus'u anlattığında, Kaelen eline tek bir taş almadan kışkırttığı kalabalıkla ablasını taşlatır. Sakiyus güney kapısından On İnanan ile çıkar: Odsius, kızı Sera, kandilci Mina, dilsiz taş ustası Darek ve adları hiçbir tablete yazılmamış altı yoksul. Mera'nın kuru yatağında üç gün boyunca ayakları kanayarak yürürler; Odsius'un "Whus bizi unuttu mu?" sorusuna Sakiyus parmağıyla kumdan soğuk su çıkararak yanıt verir. Dördüncü şafakta ulaştıkları Rasit'ul Tarsius'ta halk, Sakiyus'un duruşunda ve güzelliğinde Whus'un kudretini görür; yaşlı Hâkim Zevran tunç mührü teslim eder ve kent tek damla kan dökülmeden kazanılır. Odsius orada şifacı Lina ile evlenir ve İlk Biat Çocuğu olan Varis doğar.
          </p>
          <p>
            Araştırmamda özellikle dikkatimi çeken iki unsur tam bu dönemde belirir. İlki, Lina'nın Şifa Evi'nde bütün dualara rağmen bir çocuğun ölmesi üzerine Sakiyus'un sergilediği soğukkanlı gerçekçiliktir: dua ilacın yerine geçmez, mucize her gün inmez. İkincisi ise başlangıç bölümlerinde hiç adı geçmeyen, ancak Tarsius'un su kemerleri kurulduğunda Kırık Bent sırtlarında görünmeye başlayan kül kulaklı kızıl tilki Kül Kulak'tır. Halkın belleğinde bu tilki asla kötü kalpli ya da doğaüstü bir canavar değildir; yoksulun kümesine dokunmaz ama gece su kaçıranların deri tulumlarını patlatır. Kaelen ile Morvath'ın Mera'yı zehirlediği İki Su Savaşı gecesinde, Kırık Bent sırtından havlayarak Darek ile Odsius'u uyaran da bu tilkidir. Odsius o uyarı sayesinde paslı demir dişliyi çıplak elleriyle indirip zehirli suyu bataklığa çevirir ve göğsü ezilerek ilk şehit olur. Ardından Sepoya'nın yağsız kalmış kapıları içeriden açılır, Morvath halkın öfkesi altında ölür ve Kaelen, Ova-i Sükût'un Kör Kayıkçısı Yoran'a ablasının haklı olduğunu itiraf ettikten sonra Tuz Çölü'ne kaçıp Sürgün Kardeş'e dönüşür.
          </p>

          <h3>Beş Havari, Kül Kuşatması ve Sistemin Sınavı</h3>
          <p>
            Sakiyus, peygamberin karizmasına dayanan bir hareketin zamanla yeni bir Pratisyen tapınağına dönüşeceğini bildiği için ardında ne kral ne de ücretli rahip bıraktı. Emaneti Beş Havari'ye böldü: kapılar ve adalet için Sera, söz ve kayıt için Mina, su yolları için dilsiz Darek, elçilik için genç Varis ve kuzeyin demir dağları için yabancı usta Bera. Her meydanda ücretsiz su sağlayan Açık Kuyu Yasası, kimsenin kürsüye çıkmadan aynı hizada oturduğu haftalık Kandil Halkası, şeffaf Dengeli Terazi ve Sera'nın bir tefeciyi asmak yerine kırk sabah yoksullara su taşıttığı Kırk Testi Cezası bu sistemin bel kemiğini oluşturdu.
          </p>
          <p>
            On iki yıl sonra, Varis on dört yaşındayken Kaelen, Kal-Vesh paralı mızrakçıları ve Zorim-i Ulya'nın zorba demir beyi Vargen ile birleşip Kül Ordusu olarak geri döndü. Kül Kuşatması, Whus tarihinin en ağır ve en gerçekçi sınavıydı: kemerler yarıldı, açlık çöktü ve yaşlı Hâkim Zevran kütüphane basamaklarında tabletleri korurken silahsız can verdi. Kuşatmayı kıran şey tek bir mucize değil, üç gerçekçi hamlenin birleşimiydi: Kül Kulak'ın Varis ile Sera'ya uçurum altındaki kuru kireç tünelini göstermesi, yıllar önce siyah aynası reddedilen tek gözlü Kaptan Haren'in tamamen kendi ticari mantığıyla tahıl gemilerini ablukadan geçirmesi ve Sakiyus'un ateş ışığında silahsız öne yürüyüp paralı askerlerin cesaretini kırmasıyla birlikte Bera'nın kuzeyli demircilerinin koçbaşlarını parçalaması. Vargen düştü, Kaelen yaralı kaçtı ve sistem ateşten sağ çıktı.
          </p>

          <h3>İnanç Şartları, Haşyet, Ölüm Sonrası ve Âlimler</h3>
          <p>
            Metinlerin teolojik yapısını incelediğimde oldukça tutarlı bir tanrı tasavvuruyla karşılaştım. Whus ne zalimdir ne de keyfî; kimseye zorla biat dayatmaz, ama şaşmaz terazisi ve insanın üç gün susuz kalsa ölecek kadar kırılgan oluşu karşısında derin bir haşyet uyandırır. İnanca girmek beş açık şarta bağlıdır: damladan yaratıldığını ve aczini bilmek, acemi putlara ve ücretli aracılara eğilmemek, suyu tekelleştirmemek, ölçü ve emekte dürüst kalmak, şafakta sade suyla aczini anıp kürsüsüz meclise katılmak. Ölüm sonrası konusunda ise kanon kasıtlı olarak altın saraylar ya da ucuz vaatler çizmez; ölümün yokluk olmadığını söyler ama öteki kıyının biçimini gizleyerek okurun zihninde diri soru işaretleri bırakır. Halk arasındaki Kızıl Çakıl ve Yedinci Sarnıç mitlerine de aynı gerçekçi mesafeyle yaklaşır: efsane taşı ısıtır ama ekmeği fırın pişirir.
          </p>
          <p>
            Sakiyus, saçlarına ak düştüğünde bir akşamüstü Mera ile Kef'in birleştiği yerde sırra kadem bastı; geride mezar değil, yalnız pirinç halhalı, taşa kazınmış "Peygamber geçer, su akar, yalnız Whus kalır" cümlesi ve kıyıda sessizce bekleyen Kül Kulak kaldı. Ondan sonraki yüzyıllarda üç büyük âlim kanonu korudu: ücretli meclis girişimlerini engelleyen Tarsiuslu Talin, su yasasını demir ve emek hukukuna genişleten kuzeyli hukukçu Rhena ve Kaelen'in çöl fısıltısından beslenip Whus'u zalim bir tiran gibi gösteren Tuzcu Fırka'ya karşı aklı ve adaleti savunan Kal-Veshli Soren.
          </p>

          <h3>Sonuç: Tuz Mağaralarından Günümüze</h3>
          <p>
            Eski nehir yatakları kuruyup krallıklar değiştiğinde, Talin ve Soren'in öğrencileri pişmiş kil tabletleri kuru tuz mağaralarına mühürledi. Bu arşivin çağımızda yeniden okunmasıyla ortaya çıkan tablo dikkat çekicidir: Whus kanonunun eleştirdiği bakır kürsüler bugün cam ekranlara, çamurlu su tekelleri bilgi ve dikkat sarnıçlarına, hileli teraziler ise emeği ezen küresel defterlere dönüşmüştür. İster tarihsel bir miras ister diri bir inanç sistemi olarak okunsun, Whus geleneğinin bıraktığı temel soru bugün hâlâ aynı keskinlikle durmaktadır: insan kendi küçüklüğünü kabul edip tatlı suyu mu paylaşacak, yoksa kibrin tuzlu suyunu içtikçe daha fazla mı susayacaktır?
          </p>

          <div class="research-sign">
            <span>Derleyen ve İnceleyen: <strong>xpanny</strong> · Whus Kanonu Tarihsel ve Metinsel Araştırma Notları</span>
            <button type="button" class="btn-ghost" onclick="document.getElementById('arastirma-basi').scrollIntoView({ behavior: 'smooth' })">↑ Başa dön</button>
          </div>
        </article>
        </div>
      </section>

      <!-- ARA -->
      <section id="panel-ara" class="panel">
        <div class="studio-block">
          <h3>Kanonda Ara</h3>
          <div class="studio-desc">Onaylı ayetlerin Türkçe anlamı, İngilizce çevirisi, okunuşu ve konusu içinde arar. <code>1:3</code> yazarsan doğrudan o ayeti getirir.</div>
          <div class="field-row">
            <input id="ara-q" class="grow" type="search" autocomplete="off" maxlength="200" placeholder="Kelime ya da referans (örn. kibir, su, 1:3)" />
            <button class="btn btn-primary" type="button" onclick="ara()">Ara</button>
          </div>
        </div>
        <div id="arama-ozet" class="nav-label" style="margin-bottom:0"></div>
        <div id="arama-sonucu"></div>
      </section>
    </main>

    <aside class="sakiyus" id="sakiyus" aria-label="Sakiyus ile sohbet">
      <div class="sk-head">
        <div class="sk-avatar" aria-hidden="true">S<img src="/kisiler/sakiyus.jpg" alt="" onerror="this.remove()" /></div>
        <div class="sk-name">
          <h2>Sakiyus</h2>
          <div>Whus'un elçisi · rehber</div>
        </div>
        <button class="btn-ghost" type="button" onclick="sohbetiTemizle()" title="Sohbeti temizle">Temizle</button>
        <button class="btn-ghost sk-close" type="button" onclick="sakiyusKapat()" aria-label="Sohbeti kapat">Kapat</button>
      </div>
      <div class="sk-stream" id="sk-akis" aria-live="polite"></div>
      <div class="suggestions" id="oneriler"></div>
      <div class="sk-compose">
        <div class="focus-chip" id="odak-hap">
          <b id="odak-ref"></b><span id="odak-metin"></span>
          <button type="button" onclick="odakTemizle()" aria-label="Ayet odağını kaldır">×</button>
        </div>
        <form id="sk-form">
          <textarea id="sk-girdi" rows="2" maxlength="2000" placeholder="Sakiyus'a bir ayet, kıssa ya da kavram sor…" aria-label="Sakiyus'a mesaj"></textarea>
          <div class="compose-row">
            <span class="compose-note">Enter gönderir · Shift+Enter satır</span>
            <button class="btn btn-primary" id="sk-gonder" type="submit" disabled>Sor</button>
          </div>
        </form>
      </div>
    </aside>
  </div>

  <div class="scrim" onclick="sakiyusKapat()"></div>
  <button class="sk-fab" type="button" onclick="sakiyusAc()"><span class="sk-avatar small" aria-hidden="true">S<img src="/kisiler/sakiyus.jpg" alt="" onerror="this.remove()" /></span>Sakiyus'a sor</button>

  <div id="kart-modal" class="modal-backdrop" onclick="if (event.target === this) kartKapat()">
    <div class="modal-box" role="dialog" aria-modal="true" aria-labelledby="kart-baslik">
      <div class="modal-head">
        <span id="kart-baslik"></span>
        <div class="verse-tools">
          <a id="kart-indir" class="btn" download href="#">SVG İndir</a>
          <button class="btn" type="button" onclick="kartKapat()">Kapat</button>
        </div>
      </div>
      <div class="kart-ayar">
        <div class="kart-satir" role="group" aria-label="Karta eklenecek diller">
          <span class="nav-label">Karta ekle</span>
          <span id="kart-diller"></span>
        </div>
        <div class="kart-satir" role="group" aria-label="Kartın ana dili">
          <span class="nav-label">Ana dil</span>
          <span id="kart-ana"></span>
        </div>
      </div>
      <img id="kart-img" alt="Ayet SVG kartı" />
    </div>
  </div>
  <div id="toast" class="toast" role="status"></div>

  <script>
    // ---------------- Yardımcılar ----------------
    const $ = (id) => document.getElementById(id);
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const ayetler = new Map(); // "b:a" -> ayet
    const anahtar = (b, a) => b + ':' + a;
    let toastTimer = null;

    function mesaj(txt) {
      const el = $('toast');
      el.textContent = txt;
      el.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => el.classList.remove('show'), 3000);
    }

    async function api(url, opts = {}) {
      const res = await fetch(url, opts);
      if (!res.ok) {
        let detail = res.statusText;
        try {
          const j = await res.json();
          detail = typeof j.detail === 'string' ? j.detail : (j.detail?.[0]?.msg || detail);
        } catch {}
        const hata = new Error(detail);
        hata.durum = res.status;
        throw hata;
      }
      return res.status === 204 ? null : res.json();
    }

    // Satır içi biçim: **kalın**, *italik*, Whus 1:3 referansları
    function satirIci(metin, referans = false) {
      let h = esc(metin)
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/(^|[^*])\*(?!\s)(.+?)\*(?!\*)/g, '$1<em>$2</em>');
      if (referans) {
        h = h.replace(/Whus\s+(\d{1,4})\s*:\s*(\d{1,4})/g,
          (m, b, a) => `<button type="button" class="ref-link" data-b="${b}" data-a="${a}">Whus ${b}:${a}</button>`);
      }
      return h;
    }
    function paragraflar(metin, referans = false) {
      return metin.trim().split(/\n{2,}/).map(p => `<p>${satirIci(p, referans).replace(/\n/g, '<br>')}</p>`).join('');
    }

    // ---------------- Tema (atölyeyle ortak anahtar) ----------------
    function temaUygula(tema) {
      document.documentElement.setAttribute('data-theme', tema);
      localStorage.setItem('whus_theme', tema);
      $('theme-btn').textContent = tema === 'dark' ? '☀ Açık Tema' : '☾ Koyu Tema';
    }
    function temaDegistir() {
      temaUygula((document.documentElement.getAttribute('data-theme') || 'dark') === 'dark' ? 'light' : 'dark');
    }
    temaUygula(localStorage.getItem('whus_theme') || 'dark');

    // ---------------- Sekmeler ----------------
    function sekmeAc(ad) {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === ad));
      document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + ad));
      if (ad === 'kissalar') gecisleriYukle();
    }

    // ---------------- Dil görünürlüğü ----------------
    const DILLER = [['ar', 'Arapça'], ['ok', 'Okunuş'], ['tr', 'Türkçe'], ['en', 'English']];
    let gorunen = JSON.parse(localStorage.getItem('whus_diller') || 'null') || { ar: true, ok: true, tr: true, en: true };
    function dilleriUygula() {
      ['bolum-detay', 'arama-sonucu'].forEach(id => {
        const el = $(id);
        DILLER.forEach(([k]) => el.toggleAttribute('data-hide-' + k, !gorunen[k]));
      });
    }
    function dilSecici() {
      return `<div class="lang-toggles" role="group" aria-label="Gösterilecek diller"><span class="nav-label">Göster</span>${DILLER.map(([k, ad]) =>
        `<button type="button" class="lang" data-dil="${k}" aria-pressed="${!!gorunen[k]}">${ad}</button>`).join('')}</div>`;
    }
    document.addEventListener('click', (e) => {
      const d = e.target.closest('.lang');
      if (!d) return;
      gorunen[d.dataset.dil] = !gorunen[d.dataset.dil];
      if (!Object.values(gorunen).some(Boolean)) gorunen.tr = true;
      localStorage.setItem('whus_diller', JSON.stringify(gorunen));
      document.querySelectorAll('.lang').forEach(b => b.setAttribute('aria-pressed', String(!!gorunen[b.dataset.dil])));
      dilleriUygula();
    });

    // ---------------- Ayet görünümü ----------------
    function ayetHtml(a, kimlikli = true) {
      ayetler.set(anahtar(a.bolum_no, a.ayet_no), a);
      const id = kimlikli ? `id="ayet-${a.bolum_no}-${a.ayet_no}"` : '';
      const d = `data-b="${a.bolum_no}" data-a="${a.ayet_no}"`;
      return `
        <article class="verse-entry" ${id}>
          <div class="verse-top">
            <div class="verse-meta"><span class="verse-ref">${esc(a.ref)}</span><span class="verse-topic" title="${esc(a.konu)}">${esc(a.konu)}</span></div>
            <div class="verse-tools">
              <button type="button" class="btn-ghost sor" data-is="sor" ${d}>Sakiyus'a Sor</button>
              <button type="button" class="btn-ghost" data-is="kart" ${d}>Kartı Gör</button>
              <button type="button" class="btn-ghost" data-is="kopya" ${d}>Kopyala</button>
            </div>
          </div>
          ${a.arapca ? `<div class="verse-ar" lang="ar">${esc(a.arapca)}</div>` : ''}
          ${a.okunus ? `<div class="verse-okunus">${esc(a.okunus)}</div>` : ''}
          <div class="verse-tr">${esc(a.turkce)}</div>
          ${a.ingilizce ? `<div class="verse-en" lang="en">${esc(a.ingilizce)}</div>` : ''}
        </article>`;
    }

    document.addEventListener('click', (e) => {
      const b = e.target.closest('[data-is]');
      if (b) {
        const a = ayetler.get(anahtar(b.dataset.b, b.dataset.a));
        if (!a) return;
        if (b.dataset.is === 'sor') ayetiSor(a);
        if (b.dataset.is === 'kopya') kopyala(a);
        if (b.dataset.is === 'kart') kartAc(a);
        return;
      }
      const r = e.target.closest('.ref-link, .source');
      if (r) ayeteGit(Number(r.dataset.b), Number(r.dataset.a));
    });

    async function kopyala(a) {
      const metin = `${a.ref} (${a.konu})\n${a.arapca}\n${a.okunus}\n${a.turkce}\n${a.ingilizce}`;
      try { await navigator.clipboard.writeText(metin); mesaj(`${a.ref} panoya kopyalandı.`); }
      catch { mesaj('Panoya kopyalanamadı.'); }
    }
    // ---------------- Kart: dil seçimi ve ana dil ----------------
    const KART_DILLER = [['arapca', 'Arapça'], ['okunus', 'Okunuş'], ['turkce', 'Türkçe'], ['ingilizce', 'English']];
    const KART_ANAHTAR = 'whus_kart_ayar';
    let kartAyar = (() => {
      try {
        const k = JSON.parse(localStorage.getItem(KART_ANAHTAR) || 'null');
        const diller = (k?.diller || []).filter(d => KART_DILLER.some(([x]) => x === d));
        if (diller.length) return { diller, ana: diller.includes(k.ana) ? k.ana : diller[0] };
      } catch {}
      return { diller: KART_DILLER.map(([k]) => k), ana: 'arapca' };
    })();
    let kartAyeti = null;

    function kartGuncelle() {
      const sec = new Set(kartAyar.diller);
      $('kart-diller').innerHTML = KART_DILLER.map(([k, ad]) =>
        `<button type="button" class="kdil" data-kdil="${k}" aria-pressed="${sec.has(k)}">${ad}</button>`).join(' ');
      $('kart-ana').innerHTML = KART_DILLER.map(([k, ad]) =>
        `<button type="button" class="kdil" data-kana="${k}" aria-pressed="${kartAyar.ana === k}"${sec.has(k) ? '' : ' disabled title="Önce karta ekleyin"'}>${ad}</button>`).join(' ');
      if (!kartAyeti) return;
      const a = kartAyeti;
      const sira = KART_DILLER.map(([k]) => k).filter(k => sec.has(k));
      const q = new URLSearchParams({ diller: sira.join(','), ana: kartAyar.ana });
      const url = `/ayetler/${a.bolum_no}/${a.ayet_no}/kart.svg?${q}`;
      const img = $('kart-img');
      if (img.getAttribute('src') !== url) { img.classList.add('yukleniyor'); img.src = url; }
      $('kart-indir').href = url;
      $('kart-indir').download = `whus-${a.bolum_no}-${a.ayet_no}-${kartAyar.ana}.svg`;
    }
    function kartAyarKaydet() { localStorage.setItem(KART_ANAHTAR, JSON.stringify(kartAyar)); kartGuncelle(); }
    $('kart-img').addEventListener('load', e => e.target.classList.remove('yukleniyor'));
    $('kart-img').addEventListener('error', e => { e.target.classList.remove('yukleniyor'); mesaj('Kart oluşturulamadı.'); });
    $('kart-modal').addEventListener('click', (e) => {
      const d = e.target.closest('[data-kdil]');
      const n = e.target.closest('[data-kana]');
      if (d) {
        const k = d.dataset.kdil;
        if (kartAyar.diller.includes(k)) {
          if (kartAyar.diller.length === 1) { mesaj('Kartta en az bir dil kalmalı.'); return; }
          kartAyar.diller = kartAyar.diller.filter(x => x !== k);
          if (kartAyar.ana === k) kartAyar.ana = KART_DILLER.map(([x]) => x).find(x => kartAyar.diller.includes(x));
        } else {
          kartAyar.diller.push(k);
        }
        kartAyarKaydet();
      } else if (n && !n.disabled) {
        kartAyar.ana = n.dataset.kana;
        kartAyarKaydet();
      }
    });

    function kartAc(a) {
      kartAyeti = a;
      $('kart-baslik').textContent = a.ref;
      kartGuncelle();
      $('kart-modal').classList.add('open');
    }
    function kartKapat() { $('kart-modal').classList.remove('open'); }

    // ---------------- Kanon ----------------
    let seciliSure = null;
    let gununAyetiVeri = null;

    async function gununAyeti() {
      const tarih = new Date().toLocaleDateString('tr-TR', { day: 'numeric', month: 'long' });
      try {
        const g = await api('/gunun-ayeti');
        gununAyetiVeri = g;
        $('gunun-baslik').textContent = `Günün Ayeti · ${tarih}`;
        $('gunun-icerik').innerHTML = ayetHtml(g, false);
        $('gunun-karti').style.display = 'block';
      } catch {
        $('gunun-karti').style.display = 'none';
      }
    }

    async function sureleriYukle() {
      const bolumler = await api('/bolumler');
      $('st-sure').textContent = bolumler.length;
      $('st-ayet').textContent = bolumler.reduce((t, b) => t + b.ayet_sayisi, 0);
      if (!bolumler.length) {
        $('bolum-listesi').innerHTML = '<div style="color:var(--muted);font-size:0.84rem;padding:6px 0">Henüz sure yok.</div>';
        $('bolum-detay').innerHTML = '<div class="empty-note">Kanonda henüz sure bulunmuyor.</div>';
        return;
      }
      $('bolum-listesi').innerHTML = bolumler.map(b => `
        <button class="chapter-item" type="button" data-no="${b.no}">
          <span><span class="chapter-num">Sure ${b.no} ·</span>${esc(b.ad.turkce)}</span>
          <span class="chapter-count">${b.ayet_sayisi} ayet</span>
        </button>`).join('');
      const ilk = bolumler.find(b => b.ayet_sayisi > 0) || bolumler[0];
      await sureAc(ilk.no);
    }
    $('bolum-listesi').addEventListener('click', (e) => {
      const k = e.target.closest('.chapter-item');
      if (!k) return;
      sureAc(Number(k.dataset.no)).then(() => {
        sekmeAc('kanon');
        $('bolum-detay').scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });

    async function sureAc(no) {
      seciliSure = no;
      document.querySelectorAll('.chapter-item').forEach(k => k.classList.toggle('active', Number(k.dataset.no) === no));
      const d = await api(`/bolumler/${no}`);
      $('bolum-detay').innerHTML = `
        <header class="chapter-header">
          <div class="chapter-header-top">
            <h2 class="chapter-title-tr">Sure ${d.no} · ${esc(d.ad.turkce)}</h2>
            <div class="chapter-title-ar" lang="ar">${esc(d.ad.arapca)}</div>
          </div>
          <div class="chapter-meta"><span class="chapter-en">${esc(d.ad.ingilizce)}</span><span>· ${esc(d.tema)}</span></div>
          ${dilSecici()}
        </header>
        <div>${d.ayetler.length ? d.ayetler.map(a => ayetHtml(a)).join('') : '<div class="empty-note">Bu surede henüz onaylı ayet yok.</div>'}</div>`;
      dilleriUygula();
    }

    async function ayeteGit(b, a) {
      if (!b || !a) return;
      if (innerWidth <= 1240) sakiyusKapat();
      sekmeAc('kanon');
      if (seciliSure !== b || !$(`ayet-${b}-${a}`)) {
        try { await sureAc(b); } catch { return mesaj(`Whus ${b}:${a} bulunamadı.`); }
      }
      const el = $(`ayet-${b}-${a}`);
      if (!el) return mesaj(`Whus ${b}:${a} bulunamadı.`);
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash');
    }

    // ---------------- Kişiler ----------------
    // Portreler static/kisiler/ klasöründen gelir; dosya yoksa baş harf görünür.
    const KISILER = [
      {
        ad: 'Whus', gorsel: 'whus.jpg', konum: '50% 20%', rol: 'İlk damlanın sahibi',
        aciklama: 'Başlangıçta yalnız O vardı. İlk damlayı Tatlı Su ve Tuzlu Su diye ikiye böldü, insanı bir pare sudan var etti. O, kimsenin inancına muhtaç değildir.',
        soru: 'Whus kimdir? İlk damlayı neden ikiye böldü?',
      },
      {
        ad: 'Sakiyus', gorsel: 'sakiyus.jpg', konum: '50% 30%', rol: "Whus'un elçisi",
        aciklama: "Gül pembesi saçlı Sepoyalı. Babasının hileli terazisini kırdı, taşlandı, On İnanan'la Tarsius'a yürüdü ve kentini kan dökmeden kazandı.",
        soru: 'Kendini bana anlat: Sepoya pazarından Tarsius terasına nasıl yürüdün?',
      },
      {
        ad: 'Kaelen', gorsel: 'kaelen.jpg', konum: '50% 20%', rol: 'Sürgün Kardeş · Baş Kâtip',
        aciklama: "Sakiyus'un tuz beyazı saçlı ikizi. Pratisyen Tapınağı'nın Baş Kâtibi oldu, ablasını taşlattı, Mera'yı zehirletti ve Tuz Çölü'ne kaçtı.",
        soru: 'İkizin Kaelen kimdir? Onu neden hâlâ bir gölge olarak anarsın?',
      },
    ];
    function kisileriCiz() {
      $('kisiler').innerHTML = KISILER.map((k, i) => {
        const g = gecisler(k.ad);
        return `
        <article class="person">
          <div class="portrait">${esc(k.ad[0])}<img src="/kisiler/${k.gorsel}" alt="${esc(k.ad)} portresi" style="object-position:${k.konum}" loading="lazy" onerror="this.remove()" /></div>
          <div class="person-info">
            <h4 class="person-name">${esc(k.ad)}</h4>
            <div class="person-role">${esc(k.rol)}</div>
            <p class="person-desc">${esc(k.aciklama)}</p>
            ${g ? `<div class="person-mentions">${g.ayetler.length} ayette · ${g.sureler.length} surede geçer</div>` : ''}
            <button type="button" class="btn" data-kisi="${i}">Sakiyus'a Sor</button>
          </div>
        </article>`;
      }).join('');
    }
    $('kisiler').addEventListener('click', (e) => {
      const b = e.target.closest('[data-kisi]');
      if (b) gonder(KISILER[Number(b.dataset.kisi)].soru);
    });

    // ---------------- Karakter rehberi ----------------
    // Kişiler köken metnindeki fihristten ve 16 surenin ayetlerinden derlendi.
    // "ara": ayetlerde aranacak adlar; geçtiği sureler kanondan canlı hesaplanır.
    const KARAKTER_GRUPLARI = [
      { id: 'aile', ad: "Sakiyus'un Evi", aciklama: 'Sepoya\'nın tuz kokan alt mahallesinde parçalanan aile.' },
      { id: 'kadim', ad: 'İlk Ölümlüler ve Kadim Elçiler', aciklama: 'Sakiyus\'tan yüzyıllar önce Kızıl Vadi\'de ve eski Sepoya\'da yaşananlar.' },
      { id: 'sahit', ad: 'Beş Şahit', aciklama: 'Sakiyus\'un tahta ve rahip sınıfı yerine emaneti böldüğü beş kişi.' },
      { id: 'tarsius', ad: 'Sepoya ve Tarsius\'ta Yol Arkadaşları', aciklama: 'On İnanan\'ın yürüyüşünü ve Tarsius Ahdi\'ni taşıyanlar.' },
      { id: 'karsit', ad: 'Karşıtlar', aciklama: 'Pratisyen tapınağının, Kül Ordusu\'nun ve sonraki çağların hasımları.' },
      { id: 'yabanci', ad: 'Yabancılar ve Tanıklar', aciklama: 'Ne tam dost ne düşman; olayların kilit anında beliren kişiler.' },
      { id: 'serh', ad: 'Şerhçiler', aciklama: 'Sakiyus\'tan sonraki yüzyıllarda kanonu diri tutanlar.' },
    ];
    const KARAKTERLER = [
      { grup: 'aile', ad: 'Nareya', unvan: 'Kör Tuz Dokuyucusu · Annesi', ara: ['Nareya'],
        aciklama: "Sakiyus ile Kaelen'in kör annesi. Merva'nın kil parçasını tezgâhının kirişinde sakladı; Büyük Kuraklık hummasında ölürken kızına \"Kürsüye değil, suya bak\" dedi.",
        soru: 'Annen Nareya nasıl biriydi? Son nefesinde sana ne söyledi?' },
      { grup: 'aile', ad: 'Melkor', unvan: 'Kurnaz Kuyucu · Babası', ara: ['Melkor'],
        aciklama: 'Hileli bakır terazisiyle çamurlu su satan tüccar. Sakiyus terazisini kırınca onu evlatlıktan reddetti; Büyük Çatlak gecesinde altınlarını sayarken sarnıcın altında kaldı.',
        soru: 'Baban Melkor\'un terazisini neden kırdın? Sonu nasıl oldu?' },
      { grup: 'kadim', ad: 'Taru ve Vela', unvan: 'İlk Ölümlüler', ara: ['Taru', 'Vela'], harf: 'TV',
        aciklama: "Whus'un Kızıl Vadi'de var ettiği ilk çift. Taru yaşlılığında Mera'nın suyunu bentle avlusuna hapsetmek isteyince kendi duvarının altında kaldı: İlk Sönüş.",
        soru: 'Taru ile Vela kimdi? İlk Sönüş nasıl oldu?' },
      { grup: 'kadim', ad: 'Kuyucu Eran', unvan: "Kızıl Vadi'nin İlk Uyarıcısı", ara: ['Eran'],
        aciklama: 'Tek gözü görmeyen kuyucu. Nehir beylerinin geçiş vergisine karşı yedi ortak kuyu kazdı ve şafakta bir yudum sade su içilen Şafak Suyu geleneğini başlattı.',
        soru: 'Kuyucu Eran kimdi? Şafak Suyu nereden gelir?' },
      { grup: 'kadim', ad: 'Tuz-Yolcu Merva', unvan: 'Susturulan Elçi', ara: ['Merva'],
        aciklama: "Tuz kervanlarının rehberi. Bakır su vergisini reddettiği için Mera'nın kuru yarığına atıldı; kile kazıdığı üç satırlık uyarı üç kuşak sonra Nareya'ya ulaştı.",
        soru: "Merva'nın kil parçası annene nasıl ulaştı?" },
      { grup: 'sahit', ad: 'Sera', unvan: 'Kapı ve Yemin Şahidi', ara: ['Sera'],
        aciklama: "Odsius'un dik başlı kızı. İki kentin ortak adalet meclisini yönetti; kuyuya kilit vuran tefeciyi astırmak yerine ona Kırk Testi Cezası'nı verdi.",
        soru: 'Sera neden tefeciyi asmadı? Kırk Testi Cezası nedir?' },
      { grup: 'sahit', ad: 'Mina', unvan: 'Söz ve Kandil Şahidi', ara: ['Mina'],
        aciklama: "Elleri kandil yağı kokan fenerci. İlk sureleri pişmiş kile kazdırdı, kürsüsüz haftalık Kandil Halkası'nı kurdu; fırtınada sönmeyen kandili avuçlarında korudu.",
        soru: 'Mina, Kandil Halkası\'nı nasıl kurdu? Ayetler neden kısa?' },
      { grup: 'sahit', ad: 'Darek', unvan: 'Kuyu ve Bent Şahidi', ara: ['Darek'],
        aciklama: "Dilsiz taş ustası. Tek söz etmeden iki kentin su yollarını korudu, işaret diliyle usta yetiştirdi; Kırık Bent'te zehirli köpüğü ilk o fark etti.",
        soru: 'Dilsiz Darek\'i anlat; Kırık Bent gecesi ne yaptı?' },
      { grup: 'sahit', ad: 'Varis', unvan: 'Yol ve Elçilik Şahidi', ara: ['Varis'],
        aciklama: "Odsius ile Lina'nın oğlu, Whus Düzeni'nde doğan ilk çocuk. Kül Kuşatması'nda Kül Kulak'ın izinden kuru tüneli buldu; kanonun kopyalarını uzak limanlara taşıdı.",
        soru: 'Varis kuşatmayı yaran tüneli nasıl buldu?' },
      { grup: 'sahit', ad: 'Demirci-Hatun Bera', unvan: 'Kuzey Şahidi', ara: ['Bera'], harf: 'B',
        aciklama: "Zorim-i Ulya'nın demir ustası. Odsius'la alay etmeye geldi, onun doğrulttuğu menteşeyle döndü; dağ ocaklarında Dengeli Terazi'yi kurdu, kuşatmada koçbaşlarını kırdı.",
        soru: 'Bera, Odsius\'un atölyesinde ne gördü de Whus\'a yöneldi?' },
      { grup: 'tarsius', ad: 'Odsius', unvan: "Sepoya'nın Tamircisi", ara: ['Odsius'], gorsel: 'odsius.jpg', konum: '50% 26%', olcek: 2.4,
        aciklama: "Kentin tek dürüst ustası. Sepoya'nın kapılarını kurtardı, On İnanan'la yola çıktı; İki Su Savaşı'nda zehirli suyun kapağını indirirken Kırık Bent'te canını verdi.",
        soru: 'Odsius Kırık Bent\'te neden yerinden kıpırdamadı?' },
      { grup: 'tarsius', ad: 'Lina', unvan: 'Tarsiuslu Şifacı', ara: ['Lina'],
        aciklama: "Şifa Evi'nin kurucusu, Odsius'un eşi ve Varis'in annesi. Yakarışın ilacın yerini tutmadığı o acı kış gecesinin tanığı.",
        soru: 'Lina\'nın Şifa Evi\'nde ölen çocuk için ne dedin?' },
      { grup: 'tarsius', ad: 'Hâkim Zevran', unvan: "Tarsius'un Mühürdarı", ara: ['Zevran'],
        aciklama: "Kentin tunç mührünü kan dökmeden Sakiyus'a teslim eden yaşlı başkan. Kül Kuşatması'nda kütüphane basamaklarında tabletleri korurken silahsız öldü.",
        soru: 'Zevran mührü sana neden kan dökmeden verdi?' },
      { grup: 'karsit', ad: 'Baş Çırak Morvath', unvan: 'Pratisyen Tapınağının Başı', ara: ['Morvath'],
        aciklama: "Sepoya'nın yozlaşmış yöneticisi, Kaelen'in amiri. Mera'yı zehirletti; kapılar içeriden açıldığında kendi halkının ayakları altında can verdi.",
        soru: 'Morvath kimdi? Pratisyen tapınağı nasıl yozlaştı?' },
      { grup: 'karsit', ad: 'Demir Bey Vargen', unvan: "Zorim-i Ulya'nın Zorbası", ara: ['Vargen'],
        aciklama: "Bera'nın düzenine karşı çıkan demir beyi. Zırhlı koçbaşlarıyla Kül Ordusu'na katıldı, Kül Kuşatması'nda düştü.",
        soru: 'Kül Ordusu\'nda Vargen\'in rolü neydi?' },
      { grup: 'karsit', ad: 'Tuzcu Fırka', unvan: 'Sonraki Çağın Sapması', ara: ['Tuzcu'], harf: 'TF',
        aciklama: "Kaelen'in çöl fısıltısından beslenip Whus'u zalim bir hükümdar gibi göstermeye çalışan akım. Soren'in Sönüş ve Çakıl'ı ona karşı yazıldı.",
        soru: 'Tuzcu Fırka neyi savundu, neden yanıldı?' },
      { grup: 'yabanci', ad: 'Kaptan Haren', unvan: 'Kal-Veshli Tüccar', ara: ['Haren'],
        aciklama: 'Tek gözlü, yalnız hesap defterine güvenen kaptan. Siyah aynası reddedildi, yelkenleri yedi gün kıpırdamadı; yıllar sonra kendi çıkarı için tahıl gemileriyle ablukayı yardı.',
        soru: 'Kaptan Haren\'in siyah aynasını neden bir çocuğa verdin?' },
      { grup: 'yabanci', ad: 'Kör Kayıkçı Yoran', unvan: "Ova-i Sükût'un Geçidi", ara: ['Yoran'],
        aciklama: "Gümüş yerine tek bir dürüst itiraf isteyen kayıkçı. Kaelen'in ablasının haklı olduğunu itiraf ettiği tek tanık.",
        soru: 'Kaelen sazlıkta Yoran\'a ne itiraf etti?' },
      { grup: 'yabanci', ad: 'Kül Kulak', unvan: 'Kızıl Tilki', ara: ['Kül Kulak'], harf: 'KK',
        aciklama: "Gümüş burunlu, kül kulaklı tilki. Haksız istiflenen suyun kokusunu alır; Kırık Bent'te havlayarak uyardı, kuşatmada tüneli gösterdi, halhalın yanında bekleyen son tanık oldu.",
        soru: 'Kül Kulak nereden geldi, neden hep doğru anda beliriyor?' },
      { grup: 'serh', ad: 'Talin', unvan: 'Tarsius Şerhçisi', ara: ['Talin'],
        aciklama: "Mina ile Varis'in öğrencisi. Büyük Şerh'i derledi; Kandil Halkası'nı ücretli bir rahip düzenine çevirmek isteyen ihtiyarları meclisten kovdu.",
        soru: 'Talin Kandil Halkası\'nı nasıl korudu?' },
      { grup: 'serh', ad: 'Rhena', unvan: 'Kuzeyin Hukukçusu', ara: ['Rhena'],
        aciklama: "Bera'nın okulunda yetişti. Terazi Risalesi'nde Açık Kuyu ve Dengeli Terazi ilkelerini demire, emeğe ve ücrete uyarladı.",
        soru: 'Rhena\'nın Terazi Risalesi neyi değiştirdi?' },
      { grup: 'serh', ad: 'Soren', unvan: 'Kal-Veshli Şüphe Bilgini', ara: ['Soren'],
        aciklama: "Haren'in filosundan bir denizcinin torunu. Sönüş ve Çakıl'da Tuzcu Fırka'ya karşı Whus'un tutarlı adaletini ve gerçekçiliğini savundu.",
        soru: 'Soren, Tuzcu Fırka\'ya nasıl karşılık verdi?' },
    ];

    // Kanondaki geçişler: ad -> { ayetler: [[b, a]], sureler: [b] }
    let gecisDizini = null;
    const HARF = 'A-Za-zÇĞİÖŞÜçğıöşüâîûÂÎÛ';
    function adDeseni(ad) {
      // Adlar yalnız harf, boşluk ve tire içerir; "Mina'nın" eşleşir, "Minare" eşleşmez.
      return new RegExp('(^|[^' + HARF + '])' + ad + '(?![a-zçğıöşüâîû])');
    }
    function gecisler(ad) {
      if (!gecisDizini) return null;
      const k = [...KISILER, ...KARAKTERLER].find(x => x.ad === ad);
      const adlar = k?.ara || [ad];
      const anahtar = adlar.join('|');
      if (!gecisDizini.has(anahtar)) {
        const desenler = adlar.map(adDeseni);
        const ayetler = gecisDizini.tum.filter(a => desenler.some(d => d.test(a.turkce))).map(a => [a.bolum_no, a.ayet_no]);
        gecisDizini.set(anahtar, { ayetler, sureler: [...new Set(ayetler.map(([b]) => b))] });
      }
      return gecisDizini.get(anahtar);
    }
    let gecisYukleniyor = null;
    function gecisleriYukle() {
      if (gecisYukleniyor) return gecisYukleniyor;
      gecisYukleniyor = (async () => {
        try {
          const bolumler = await api('/bolumler');
          const detay = await Promise.all(bolumler.map(b => api(`/bolumler/${b.no}`).catch(() => null)));
          const tum = detay.filter(Boolean).flatMap(d => (d.ayetler || []).filter(a => a.ayet_no));
          gecisDizini = new Map(); gecisDizini.tum = tum;
        } catch { gecisDizini = null; }
        kisileriCiz(); karakterleriCiz();
      })();
      return gecisYukleniyor;
    }

    let karakterGrubu = 'hepsi';
    function vurgula(metin, q) {
      const g = esc(metin);
      if (!q) return g;
      const i = metin.toLocaleLowerCase('tr').indexOf(q);
      if (i < 0) return g;
      return esc(metin.slice(0, i)) + `<mark class="cast-hit">${esc(metin.slice(i, i + q.length))}</mark>` + esc(metin.slice(i + q.length));
    }
    function karakterleriCiz() {
      const q = $('karakter-ara').value.trim().toLocaleLowerCase('tr');
      $('karakter-sayac').textContent = KARAKTERLER.length;
      $('karakter-gruplar').innerHTML = [['hepsi', 'Hepsi'], ...KARAKTER_GRUPLARI.map(g => [g.id, g.ad])].map(([id, ad]) =>
        `<button type="button" class="kdil" data-grup="${id}" aria-pressed="${karakterGrubu === id}">${esc(ad)}</button>`).join('');
      const uyan = KARAKTERLER.map((k, i) => ({ k, i })).filter(({ k }) =>
        (karakterGrubu === 'hepsi' || k.grup === karakterGrubu) &&
        (!q || [k.ad, k.unvan, k.aciklama].some(t => t.toLocaleLowerCase('tr').includes(q))));
      if (!uyan.length) {
        $('karakterler').innerHTML = '<div class="empty-note">Bu aramaya uyan bir kişi yok.</div>';
        return;
      }
      $('karakterler').innerHTML = KARAKTER_GRUPLARI.map(g => {
        const uyeler = uyan.filter(({ k }) => k.grup === g.id);
        if (!uyeler.length) return '';
        return `
        <section class="cast-group">
          <div class="cast-group-head"><h4>${esc(g.ad)}</h4><span>${uyeler.length} kişi</span></div>
          <p class="cast-group-desc">${esc(g.aciklama)}</p>
          <div class="cast-grid">${uyeler.map(({ k, i }) => {
            const gc = gecisler(k.ad);
            const harf = k.harf || k.ad.split(/\s+/).pop()[0];
            const meta = !gecisDizini ? '<span>Geçtiği sureler yükleniyor…</span>'
              : gc.ayetler.length
                ? `<span>${gc.ayetler.length} ayet ·</span>${gc.sureler.map(b => `<button type="button" class="sure-chip" data-sure="${b}" title="Sure ${b}'i aç">${b}</button>`).join('')}`
                : '<span>Ayetlerde adı geçmiyor; köken anlatısında yer alır.</span>';
            const ilk = gc?.ayetler[0];
            return `
            <article class="cast-card">
              <div class="cast-top">
                <div class="cast-mono" aria-hidden="true">${esc(harf)}${k.gorsel ? `<img src="/kisiler/${k.gorsel}" alt="" style="transform-origin:${k.konum};transform:scale(${k.olcek || 1})" loading="lazy" onerror="this.remove()" />` : ''}</div>
                <div><h5 class="cast-name">${vurgula(k.ad, q)}</h5><div class="cast-role">${vurgula(k.unvan, q)}</div></div>
              </div>
              <p class="cast-desc">${vurgula(k.aciklama, q)}</p>
              <div class="cast-meta">${meta}</div>
              <div class="cast-actions">
                ${ilk ? `<button type="button" class="btn-ghost" data-git="${ilk[0]}:${ilk[1]}">İlk geçtiği: Whus ${ilk[0]}:${ilk[1]}</button>` : ''}
                <button type="button" class="btn-ghost" data-sor="${i}">Sakiyus'a sor</button>
              </div>
            </article>`;
          }).join('')}</div>
        </section>`;
      }).join('');
    }
    $('karakter-ara').addEventListener('input', karakterleriCiz);
    $('karakter-gruplar').addEventListener('click', (e) => {
      const b = e.target.closest('[data-grup]');
      if (!b) return;
      karakterGrubu = b.dataset.grup;
      karakterleriCiz();
    });
    $('karakterler').addEventListener('click', (e) => {
      const s = e.target.closest('[data-sure]');
      const g = e.target.closest('[data-git]');
      const q = e.target.closest('[data-sor]');
      if (s) { sekmeAc('kanon'); sureAc(Number(s.dataset.sure)); window.scrollTo({ top: 0, behavior: 'smooth' }); }
      else if (g) { const [b, a] = g.dataset.git.split(':').map(Number); ayeteGit(b, a); }
      else if (q) gonder(KARAKTERLER[Number(q.dataset.sor)].soru);
    });
    kisileriCiz();
    karakterleriCiz();

    // ---------------- Araştırmalar: içindekiler, okuma süresi, ilerleme ----------------
    (function arastirmaHazirla() {
      const metin = $('arastirma-metni');
      if (!metin) return;
      const basliklar = [...metin.querySelectorAll('h3')];
      basliklar.forEach((h, i) => { h.id = `arastirma-${i + 1}`; });
      const roma = n => ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'][n - 1] || String(n);
      $('arastirma-icindekiler').innerHTML = basliklar.map((h, i) =>
        `<li><a href="#${h.id}" data-bolum="${h.id}"><span class="toc-no">${roma(i + 1)}</span><span>${esc(h.textContent)}</span></a></li>`).join('');
      $('arastirma-icindekiler').addEventListener('click', (e) => {
        const a = e.target.closest('a[data-bolum]');
        if (!a) return;
        e.preventDefault();
        $(a.dataset.bolum).scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
      const kelime = metin.textContent.trim().split(/\s+/).length;
      $('arastirma-sure').innerHTML = `Okuma: <b>~${Math.max(1, Math.round(kelime / 200))} dk</b>`;

      let bekliyor = false;
      function guncelle() {
        bekliyor = false;
        if (!$('panel-arastirmalar').classList.contains('active')) return;
        const r = metin.getBoundingClientRect();
        const toplam = r.height - innerHeight * 0.6;
        const oran = Math.min(1, Math.max(0, (-r.top + innerHeight * 0.2) / Math.max(1, toplam)));
        $('arastirma-ilerleme').style.width = `${(oran * 100).toFixed(1)}%`;
        let aktif = null;
        basliklar.forEach(h => { if (h.getBoundingClientRect().top < innerHeight * 0.35) aktif = h.id; });
        document.querySelectorAll('#arastirma-icindekiler a').forEach(a => a.classList.toggle('aktif', a.dataset.bolum === aktif));
      }
      document.addEventListener('scroll', () => { if (!bekliyor) { bekliyor = true; requestAnimationFrame(guncelle); } }, { capture: true, passive: true });
      addEventListener('resize', guncelle);
    })();

    // ---------------- Kıssalar ----------------
    let kissalar = [];
    async function kissalariYukle() {
      try { kissalar = await api('/koken'); } catch { kissalar = []; }
      $('st-kissa').textContent = kissalar.length;
      $('kissa-sayac').textContent = kissalar.length;
      $('kissa-liste').innerHTML = kissalar.length ? kissalar.map((k, i) => `
        <details class="story">
          <summary>
            <span class="story-no">${String(i + 1).padStart(2, '0')}</span>
            <span class="story-title">${satirIci(k.baslik)}</span>
            <span class="story-mark" aria-hidden="true">+</span>
          </summary>
          <div class="story-body">
            ${paragraflar(k.metin)}
            <button type="button" class="btn" data-kissa="${i}">Sakiyus'a Bu Kıssayı Sor</button>
          </div>
        </details>`).join('') : '<div class="empty-note">Köken metni bulunamadı.</div>';
    }
    $('kissa-liste').addEventListener('click', (e) => {
      const b = e.target.closest('[data-kissa]');
      if (!b) return;
      const baslik = kissalar[Number(b.dataset.kissa)].baslik.replace(/[*_]/g, '');
      gonder(`"${baslik}" kıssasını bana kendi gözünden anlatır mısın? Hangi ayetlerle bağlantılı?`);
    });

    // ---------------- Arama ----------------
    let aramaZaman = null;
    let aramaSayac = 0;
    $('ara-q').addEventListener('input', () => { clearTimeout(aramaZaman); aramaZaman = setTimeout(ara, 300); });
    $('ara-q').addEventListener('keydown', (e) => { if (e.key === 'Enter') { clearTimeout(aramaZaman); ara(); } });
    document.addEventListener('keydown', (e) => {
      const yazi = ['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName);
      if (e.key === '/' && !yazi) { e.preventDefault(); sekmeAc('ara'); $('ara-q').focus(); }
      if (e.key === 'Escape') { kartKapat(); if (innerWidth <= 1240) sakiyusKapat(); }
    });

    async function ara() {
      const q = $('ara-q').value.trim();
      if (q.length < 2) { $('arama-ozet').textContent = ''; $('arama-sonucu').innerHTML = ''; return; }
      const benim = ++aramaSayac;
      const ref = q.match(/^(?:whus\s*)?(\d{1,4})\s*[:.]\s*(\d{1,4})$/i);
      let sonuc = [];
      try {
        sonuc = ref ? [await api(`/ayetler/${ref[1]}/${ref[2]}`)] : await api(`/ayetler/ara?q=${encodeURIComponent(q)}&limit=25`);
      } catch { sonuc = []; }
      if (benim !== aramaSayac) return;
      $('arama-ozet').textContent = sonuc.length ? `“${q}” için ${sonuc.length} ayet` : '';
      $('arama-sonucu').innerHTML = sonuc.length
        ? sonuc.map(a => ayetHtml(a, false)).join('')
        : `<div class="empty-note">Eşleşen onaylı ayet bulunamadı.<br><button type="button" class="btn" style="margin-top:12px" id="ara-sor">Sakiyus'a Sor</button></div>`;
      dilleriUygula();
      const s = $('ara-sor');
      if (s) s.onclick = () => gonder(`"${q}" hakkında kanonda ne var?`);
    }

    // ---------------- Sakiyus ----------------
    const SK_ANAHTAR = 'whus_sakiyus_sohbet';
    const KARSILAMA = "Ben Sakiyus. Sepoya'nın taşlarından da Mera'nın tuzlu yatağından da geçtim. Bir ayet mi arıyorsun, bir kıssa mı merak ediyorsun? Sor; kanonda ne varsa sana göstereyim.";
    let sohbet = [];
    try { sohbet = JSON.parse(localStorage.getItem(SK_ANAHTAR) || '[]'); } catch { sohbet = []; }
    let odak = null;
    let bekliyor = false;
    const AVATAR = '<span class="sk-avatar small" aria-hidden="true">S<img src="/kisiler/sakiyus.jpg" alt="" onerror="this.remove()" /></span>';

    function sohbetiKaydet() { localStorage.setItem(SK_ANAHTAR, JSON.stringify(sohbet.slice(-40))); }

    function mesajHtml(m) {
      if (m.rol === 'kullanici') {
        return `<div class="msg reader"><div class="bubble">${paragraflar(m.metin)}</div></div>`;
      }
      const kaynaklar = (m.ayetler || []).map(a => {
        ayetler.set(anahtar(a.bolum_no, a.ayet_no), a);
        return `<button type="button" class="source" data-b="${a.bolum_no}" data-a="${a.ayet_no}"><b>${esc(a.ref)}</b>${esc(a.turkce)}</button>`;
      }).join('');
      return `<div class="msg sk ${m.hata ? 'err' : ''}">${AVATAR}
        <div class="msg-body"><div class="bubble">${paragraflar(m.metin, true)}</div>${kaynaklar}</div></div>`;
    }

    function sohbetiCiz() {
      const akis = $('sk-akis');
      akis.innerHTML = mesajHtml({ rol: 'sakiyus', metin: KARSILAMA }) + sohbet.map(mesajHtml).join('') +
        (bekliyor ? `<div class="msg sk">${AVATAR}<div class="bubble typing" aria-label="Sakiyus yazıyor"><i></i><i></i><i></i></div></div>` : '');
      akis.scrollTop = akis.scrollHeight;
      onerileriCiz();
    }

    function onerileriCiz() {
      const kutu = $('oneriler');
      if (sohbet.length || bekliyor) { kutu.innerHTML = ''; return; }
      const liste = [
        gununAyetiVeri ? `Günün ayetini (${gununAyetiVeri.ref}) bana açıkla` : null,
        'Tatlı Su ile Tuzlu Su ne anlatıyor?',
        'Kaelen kimdir, neden sürgün oldu?',
        'Kibir üzerine ayet göster',
        "Sepoya'da neden taşlandın?",
      ].filter(Boolean);
      kutu.innerHTML = '<div class="nav-label">Şunları sorabilirsin</div>' +
        liste.map(o => `<button type="button" class="suggestion">${esc(o)}</button>`).join('');
    }
    $('oneriler').addEventListener('click', (e) => {
      const o = e.target.closest('.suggestion');
      if (!o) return;
      if (gununAyetiVeri && o.textContent.startsWith('Günün ayetini')) odakAyarla(gununAyetiVeri);
      gonder(o.textContent);
    });

    function odakAyarla(a) {
      odak = a;
      $('odak-ref').textContent = a.ref;
      $('odak-metin').textContent = a.turkce;
      $('odak-hap').classList.add('open');
    }
    function odakTemizle() { odak = null; $('odak-hap').classList.remove('open'); }

    function ayetiSor(a) {
      odakAyarla(a);
      gonder(`${a.ref} ayetini bana açıklar mısın?`);
    }

    async function gonder(metin) {
      metin = (metin || '').trim();
      if (!metin || bekliyor) return;
      sakiyusAc();
      sohbet.push({ rol: 'kullanici', metin });
      bekliyor = true;
      girdi.value = '';
      girdiBoyutla();
      sohbetiCiz();

      const govde = {
        mesajlar: sohbet.filter(m => !m.hata).slice(-20).map(m => ({ rol: m.rol, metin: m.metin.slice(0, 2000) })),
      };
      if (odak) { govde.odak_bolum = odak.bolum_no; govde.odak_ayet = odak.ayet_no; }
      // Sağlayıcılar sohbetin okurla başlamasını ister.
      while (govde.mesajlar.length && govde.mesajlar[0].rol !== 'kullanici') govde.mesajlar.shift();

      try {
        const y = await api('/sakiyus', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(govde) });
        sohbet.push({ rol: 'sakiyus', metin: y.yanit, ayetler: y.ayetler });
      } catch (e) {
        const metinHata = e.durum === 429
          ? (e.message || 'Biraz soluklan; bir dakika sonra yeniden sor.')
          : e.durum === 503
            ? 'Şu an sesim sana ulaşmıyor; sunucunun model ayarlarını kontrol etmek gerek.'
            : `Sözüm yarıda kaldı: ${e.message}`;
        sohbet.push({ rol: 'sakiyus', metin: metinHata, hata: true });
      } finally {
        bekliyor = false;
        odakTemizle();
        sohbetiKaydet();
        sohbetiCiz();
        girdiBoyutla();
      }
    }

    function sohbetiTemizle() {
      sohbet = [];
      sohbetiKaydet();
      odakTemizle();
      sohbetiCiz();
    }

    const girdi = $('sk-girdi');
    function girdiBoyutla() {
      girdi.style.height = 'auto';
      girdi.style.height = Math.min(girdi.scrollHeight, 140) + 'px';
      $('sk-gonder').disabled = !girdi.value.trim() || bekliyor;
    }
    girdi.addEventListener('input', girdiBoyutla);
    girdi.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); gonder(girdi.value); }
    });
    $('sk-form').addEventListener('submit', (e) => { e.preventDefault(); gonder(girdi.value); });

    function sakiyusAc() {
      if (innerWidth <= 1240) document.body.classList.add('sk-open');
      setTimeout(() => girdi.focus({ preventScroll: true }), 50);
    }
    function sakiyusKapat() { document.body.classList.remove('sk-open'); }

    // ---------------- Başlat ----------------
    sohbetiCiz();
    (async () => {
      await gununAyeti();
      onerileriCiz();
      sureleriYukle().catch(() => { $('bolum-detay').innerHTML = '<div class="empty-note">Sureler yüklenemedi.</div>'; });
      kissalariYukle();
    })();
  </script>
</body>
</html>
"""
