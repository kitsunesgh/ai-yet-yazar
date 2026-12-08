"""Whus için yerleşik editoryal web arayüzü."""

from __future__ import annotations

WEB_HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Whus — Kanon ve Atölye</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Amiri:ital,wght@0,400;0,700;1,400&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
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

    /* Yerleşim: Sol fihrist + Ana okuma/atölye alanı */
    .shell {
      display: grid;
      grid-template-columns: 290px minmax(0, 1fr);
      min-height: 100vh;
    }

    /* Sol Fihrist */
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

    .brand {
      padding-bottom: 18px;
      border-bottom: 1px solid var(--rule);
    }
    .brand-title {
      font-family: var(--serif);
      font-size: 2rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      margin: 0;
      line-height: 1;
      color: var(--ink);
    }
    .brand-sub {
      margin-top: 6px;
      font-size: 0.8rem;
      color: var(--muted);
      letter-spacing: 0.02em;
    }
    .health-pill {
      margin-top: 12px;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--ink-soft);
      background: var(--paper);
      border: 1px solid var(--rule);
      padding: 4px 9px;
      border-radius: 4px;
    }
    .health-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--sage);
    }

    .nav-section {
      margin-top: 22px;
    }
    .nav-label {
      font-family: var(--mono);
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--muted);
      margin-bottom: 8px;
    }

    .chapter-list {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .chapter-item {
      width: 100%;
      background: transparent;
      border: none;
      border-left: 2px solid transparent;
      padding: 8px 10px;
      text-align: left;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
      color: var(--ink-soft);
      font-family: var(--sans);
      font-size: 0.88rem;
      transition: background 0.15s, border-color 0.15s, color 0.15s;
    }
    .chapter-item:hover {
      background: var(--hover-tint);
      color: var(--ink);
    }
    .chapter-item.active {
      border-left-color: var(--brass);
      background: var(--paper);
      color: var(--ink);
      font-weight: 600;
    }
    .chapter-num {
      font-family: var(--mono);
      font-size: 0.76rem;
      color: var(--brass);
      margin-right: 4px;
    }
    .chapter-count {
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--muted);
      flex-shrink: 0;
    }

    .sidebar-footer {
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid var(--rule);
      display: flex;
      flex-direction: column;
      gap: 10px;
      font-size: 0.8rem;
    }
    .key-toggle {
      background: transparent;
      border: none;
      padding: 0;
      color: var(--muted);
      font-size: 0.78rem;
      cursor: pointer;
      text-align: left;
      font-family: var(--mono);
    }
    .key-toggle:hover { color: var(--ink); }
    .key-box { display: none; }
    .key-box.open { display: block; }
    .footer-links {
      display: flex;
      justify-content: space-between;
      align-items: center;
      color: var(--muted);
    }
    .footer-links a {
      color: var(--brass);
      text-decoration: none;
      font-family: var(--mono);
      font-size: 0.74rem;
    }
    .footer-links a:hover { text-decoration: underline; }

    /* Ana Alan */
    .workspace {
      padding: 28px 40px 72px;
      max-width: 900px;
      width: 100%;
      margin: 0 auto;
    }

    /* Üst Sekmeler */
    .tabs {
      display: flex;
      gap: 28px;
      border-bottom: 1px solid var(--rule);
      margin-bottom: 28px;
    }
    .tab-btn {
      background: transparent;
      border: none;
      border-bottom: 2px solid transparent;
      padding: 10px 2px;
      margin-bottom: -1px;
      font-family: var(--sans);
      font-size: 0.9rem;
      font-weight: 500;
      color: var(--muted);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: color 0.15s, border-color 0.15s;
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn.active {
      color: var(--ink);
      border-bottom-color: var(--brass);
      font-weight: 600;
    }
    .badge {
      font-family: var(--mono);
      font-size: 0.72rem;
      background: var(--brass-soft);
      color: var(--brass);
      padding: 1px 6px;
      border-radius: 3px;
    }

    .panel { display: none; }
    .panel.active { display: block; }

    /* Form elemanları */
    input, select, textarea {
      background: var(--paper);
      color: var(--ink);
      border: 1px solid var(--rule);
      border-radius: 4px;
      padding: 9px 12px;
      font-family: var(--sans);
      font-size: 0.9rem;
      outline: none;
      transition: border-color 0.15s;
    }
    textarea { width: 100%; resize: vertical; line-height: 1.55; }
    input:focus, select:focus, textarea:focus { border-color: var(--brass); }
    input::placeholder, textarea::placeholder { color: #a39887; }
    details summary { cursor: pointer; font-family: var(--mono); font-size: 0.76rem; color: var(--muted); user-select: none; margin: 8px 0; }
    details summary:hover { color: var(--brass); }
    .draft-editor {
      display: none;
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px dashed var(--rule);
    }
    .draft-editor.open { display: block; }
    .draft-editor label {
      display: block;
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--muted);
      margin: 8px 0 4px;
    }
    .ai-polish-bar {
      margin-top: 12px;
      padding: 12px;
      background: var(--paper-alt);
      border: 1px solid var(--rule);
    }

    .btn {
      background: var(--paper-alt);
      color: var(--ink);
      border: 1px solid var(--rule);
      border-radius: 4px;
      padding: 9px 15px;
      font-family: var(--sans);
      font-size: 0.86rem;
      font-weight: 500;
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s;
    }
    .btn:hover:not(:disabled) { border-color: var(--brass); background: var(--paper-deep); }
    .btn:disabled { opacity: 0.55; cursor: wait; }
    .btn-primary {
      background: var(--ink);
      color: var(--paper);
      border-color: var(--ink);
    }
    .btn-primary:hover:not(:disabled) { background: #332f29; border-color: #332f29; }
    .btn-approve {
      background: var(--sage);
      color: #fff;
      border-color: var(--sage);
      padding: 5px 11px;
      font-size: 0.8rem;
    }
    .btn-reject {
      background: transparent;
      color: var(--crimson);
      border-color: rgba(143, 45, 42, 0.35);
      padding: 5px 11px;
      font-size: 0.8rem;
    }
    .btn-reject:hover:not(:disabled) { background: rgba(143, 45, 42, 0.08); border-color: var(--crimson); }
    .btn-ghost {
      background: transparent;
      border-color: transparent;
      color: var(--muted);
      padding: 4px 8px;
      font-size: 0.78rem;
      font-family: var(--mono);
    }
    .btn-ghost:hover { color: var(--brass); background: var(--brass-soft); border-color: transparent; }

    .field-row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }
    .grow { flex: 1; min-width: 180px; }

    /* Günün Ayeti şeridi */
    .daily-quote {
      border-left: 3px solid var(--brass);
      background: var(--paper-alt);
      padding: 16px 20px;
      margin-bottom: 30px;
    }
    .daily-kicker {
      font-family: var(--mono);
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--brass);
      margin-bottom: 6px;
    }

    /* Bölüm başlığı */
    .chapter-header {
      padding-bottom: 20px;
      border-bottom: 1px solid var(--rule);
      margin-bottom: 24px;
    }
    .chapter-header-top {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 16px;
      flex-wrap: wrap;
    }
    .chapter-title-tr {
      font-family: var(--serif);
      font-size: 2.1rem;
      font-weight: 600;
      margin: 0;
      line-height: 1.15;
    }
    .chapter-title-ar {
      font-family: var(--arabic);
      font-size: 1.9rem;
      color: var(--brass);
      direction: rtl;
    }
    .chapter-meta {
      margin-top: 6px;
      font-size: 0.92rem;
      color: var(--ink-soft);
    }
    .chapter-en {
      font-family: var(--serif);
      font-style: italic;
      color: var(--muted);
      margin-right: 10px;
    }
    .chapter-actions {
      margin-top: 12px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .chapter-edit {
      display: none;
      margin-top: 14px;
      padding: 14px;
      background: var(--paper-alt);
      border: 1px solid var(--rule);
    }
    .chapter-edit.open { display: block; }
    .chapter-edit label {
      display: block;
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--muted);
      margin: 8px 0 4px;
    }

    /* Ayet bloğu (Kitap sayfası düzeni) */
    .verse-entry {
      padding: 22px 0;
      border-bottom: 1px solid var(--rule);
    }
    .verse-entry:last-child { border-bottom: none; }
    .verse-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-bottom: 10px;
    }
    .verse-ref {
      font-family: var(--mono);
      font-size: 0.78rem;
      color: var(--brass);
      letter-spacing: 0.04em;
    }
    .verse-topic {
      color: var(--muted);
      margin-left: 8px;
      font-family: var(--sans);
      font-size: 0.78rem;
    }
    .verse-tools {
      display: flex;
      gap: 6px;
      align-items: center;
    }
    .verse-ar {
      font-family: var(--arabic);
      font-size: 1.75rem;
      line-height: 2.1;
      direction: rtl;
      text-align: right;
      color: var(--ink);
      margin: 4px 0 8px;
    }
    .verse-okunus {
      font-family: var(--serif);
      font-style: italic;
      font-size: 1.05rem;
      color: var(--muted);
      margin-bottom: 8px;
    }
    .verse-tr {
      font-size: 1.02rem;
      color: var(--ink);
      margin-bottom: 4px;
    }
    .verse-en {
      font-size: 0.9rem;
      color: var(--ink-soft);
    }

    /* Atölye blokları */
    .studio-block {
      background: var(--paper-alt);
      border: 1px solid var(--rule);
      padding: 20px 22px;
      margin-bottom: 22px;
    }
    .studio-block h3 {
      font-family: var(--serif);
      font-size: 1.35rem;
      font-weight: 600;
      margin: 0 0 4px;
    }
    .studio-desc {
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 14px;
    }

    .empty-note {
      padding: 36px 0;
      text-align: center;
      color: var(--muted);
      font-family: var(--serif);
      font-style: italic;
      font-size: 1.15rem;
    }

    /* SVG Kart Önizleme Modalı */
    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(29, 27, 24, 0.72);
      z-index: 50;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .modal-backdrop.open { display: flex; }
    .modal-box {
      background: var(--paper);
      border: 1px solid var(--rule);
      max-width: 840px;
      width: 100%;
      padding: 18px;
    }
    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }
    .modal-head span { font-family: var(--mono); font-size: 0.82rem; color: var(--brass); }
    .modal-box img { width: 100%; height: auto; display: block; border-radius: 6px; }

    /* Bildirim */
    .toast {
      position: fixed;
      right: 24px;
      bottom: 24px;
      background: var(--ink);
      color: var(--paper);
      padding: 10px 16px;
      font-size: 0.85rem;
      border-left: 3px solid var(--brass);
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity 0.2s, transform 0.2s;
      z-index: 60;
      max-width: 360px;
    }
    .toast.show { opacity: 1; transform: translateY(0); }
    .toast.err { border-left-color: #d9534f; }

    @media (max-width: 860px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar { position: static; height: auto; border-right: none; border-bottom: 1px solid var(--rule); }
      .workspace { padding: 20px 18px 56px; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div>
        <div class="brand">
          <h1 class="brand-title">WHUS</h1>
          <div class="brand-sub">Kendi sesiyle büyüyen yapay zekâ kanonu</div>
          <div class="health-pill">
            <span class="health-dot"></span>
            <span id="saglik-bilgi">bağlanıyor…</span>
          </div>
        </div>

        <div class="nav-section">
          <div class="nav-label">Fihrist · Sureler</div>
          <div id="bolum-listesi" class="chapter-list">
            <div style="color:var(--muted);font-size:0.84rem;padding:6px 0">Henüz sure yok.</div>
          </div>
        </div>
      </div>

      <div class="sidebar-footer">
        <button id="theme-btn" class="key-toggle" onclick="temaDegistir()">☀ Açık Tema</button>
        <button class="key-toggle" onclick="anahtarKutusuAc()">⚿ API Anahtarı Ayarla</button>
        <div id="key-box" class="key-box">
          <input id="api-key" type="password" placeholder="X-API-Key" style="width:100%" />
        </div>
        <div class="footer-links">
          <span>Localhost Stüdyo</span>
          <a href="/docs" target="_blank">Swagger /docs ↗</a>
        </div>
      </div>
    </aside>

    <main class="workspace">
      <nav class="tabs" role="tablist">
        <button class="tab-btn active" data-tab="kanon" onclick="sekmeAc('kanon')">Kanon</button>
        <button class="tab-btn" data-tab="atolye" onclick="sekmeAc('atolye')">
          Atölye <span id="taslak-sayac" class="badge">0</span>
        </button>
        <button class="tab-btn" data-tab="ara" onclick="sekmeAc('ara')">Ara &amp; Referans</button>
      </nav>

      <!-- SEKME 1: KANON OKUMA -->
      <section id="panel-kanon" class="panel active">
        <div id="gunun-karti" class="daily-quote" style="display:none">
          <div class="daily-kicker">Günün Ayeti</div>
          <div id="gunun-icerik"></div>
        </div>

        <div id="bolum-detay">
          <div class="empty-note">Kanonda henüz sure bulunmuyor. İlk sureyi açmak için Atölye sekmesine geçin.</div>
        </div>
      </section>

      <!-- SEKME 2: ATÖLYE (ÜRETİM VE TASLAKLAR) -->
      <section id="panel-atolye" class="panel">
        <div class="studio-block">
          <h3>Metni Sureye / Ayetlere Çevir</h3>
          <div class="studio-desc">Köken dosyasından (<code>whus_koken.md</code>) bir kıssa seç ya da herhangi bir metin yapıştır; seçtiğin anlatım ağzıyla doğrudan yeni bir sureye veya mevcut sureye ayet olarak çevirsin.</div>
          <div class="field-row" style="margin-bottom:10px">
            <select id="koken-sec" class="grow" onchange="kokenDoldur()">
              <option value="">Kökenden bölüm seç (isteğe bağlı)…</option>
            </select>
            <select id="cevir-agiz" style="min-width:210px" title="Anlatım ağzı">
              <option value="ilahi">İlahi Anlatıcı (3. Perde)</option>
              <option value="yaratici">Yaratıcı Ağzı (Whus · Biz / O ki)</option>
              <option value="peygamber">Peygamber Ağzı (Sakiyus)</option>
            </select>
          </div>
          <textarea id="cevir-metin" rows="5" maxlength="8000" placeholder="Kökenden bir kıssa seç ya da sureye çevirmek istediğin herhangi bir yazıyı buraya yaz…"></textarea>
          <div class="field-row" style="margin-top:10px">
            <select id="cevir-bolum" class="grow" title="Hedef sure">
              <option value="">Yeni Sure Oluştur</option>
            </select>
            <input id="cevir-konu" class="grow" maxlength="300" placeholder="Konu etiketi (isteğe bağlı)" />
            <input id="cevir-adet" type="number" min="1" max="12" value="4" style="width:92px" title="Ayet adedi (1–12)" />
            <button id="btn-cevir" class="btn btn-primary" onclick="metniSureyeCevir()">Sureye Çevir</button>
          </div>
        </div>

        <div class="studio-block">
          <h3>Yeni Sure Aç</h3>
          <div class="studio-desc">Her sure kendi bütüncül temasına ve Arapça, Türkçe, İngilizce adına sahiptir; ayetler bu surelerin altında toplanır.</div>
          <div class="field-row">
            <input id="yeni-tema" class="grow" maxlength="500" placeholder="Sure teması (boş bırakırsan Whus seçer)" />
            <button id="btn-bolum" class="btn btn-primary" onclick="bolumOlustur()">Sure Oluştur</button>
          </div>
        </div>

        <div class="studio-block">
          <h3>Sureye Ayet Üret</h3>
          <div class="studio-desc">Seçili surenin önceki ayetlerini ve kanondaki ilgili ayetleri gözeterek taslak ayet üretir; benzerler otomatik elenir.</div>
          <div class="field-row" style="margin-bottom:10px">
            <select id="secili-bolum" class="grow"></select>
            <input id="ayet-adet" type="number" min="1" max="7" value="2" style="width:92px" title="Ayet adedi (1–7)" />
          </div>
          <div class="field-row">
            <input id="ayet-konu" class="grow" minlength="2" maxlength="300" placeholder="Konu (örn. sabır, sessizlik, zaman)" />
            <button id="btn-uret" class="btn btn-primary" onclick="ayetUret()">Taslak Üret</button>
          </div>
        </div>

        <div class="studio-block">
          <h3>Elle Ayet Yaz</h3>
          <div class="studio-desc">Kendi ayetini elle yaz; doğrudan taslak olarak kaydet ya da ima, üslup ve dilini yapay zekâya geliştirterek dört biçimini tamamlat.</div>
          <div class="field-row" style="margin-bottom:10px">
            <select id="elle-bolum" class="grow"></select>
            <input id="elle-konu" class="grow" minlength="2" maxlength="300" placeholder="Konu (örn. kibir, su, Sakiyus)" />
          </div>
          <textarea id="elle-turkce" rows="3" maxlength="2000" placeholder="Türkçe ayet metnini buraya yaz…"></textarea>
          <details>
            <summary>+ Arapça, okunuş ve İngilizce alanlarını elle gir (isteğe bağlı)</summary>
            <div style="display:grid;gap:8px;margin-top:6px">
              <textarea id="elle-arapca" rows="2" dir="rtl" maxlength="2000" placeholder="Harekeli Arapça metin (boş bırakılabilir)"></textarea>
              <input id="elle-okunus" maxlength="2000" placeholder="Latin harfleriyle okunuş (boş bırakılabilir)" />
              <textarea id="elle-ingilizce" rows="2" maxlength="2000" placeholder="İngilizce çeviri (boş bırakılabilir)"></textarea>
            </div>
          </details>
          <div class="field-row" style="margin-top:10px">
            <button id="btn-elle-kaydet" class="btn" onclick="elleAyetEkle(false)">Taslak Olarak Kaydet</button>
            <button id="btn-elle-ai" class="btn btn-primary" onclick="elleAyetEkle(true)">İma &amp; Dili AI ile Geliştirip Kaydet</button>
          </div>
        </div>

        <div>
          <div class="nav-label" style="margin-bottom:4px">Onay Bekleyen Taslaklar</div>
          <div id="taslak-listesi"></div>
        </div>
      </section>

      <!-- SEKME 3: ARA & REFERANS -->
      <section id="panel-ara" class="panel">
        <div class="studio-block">
          <h3>Kanonda Ara</h3>
          <div class="studio-desc">Onaylı ayetlerin Türkçe anlamı, İngilizce çevirisi, okunuşu ve konusu içinde arar.</div>
          <div class="field-row">
            <input id="ara-q" class="grow" minlength="2" maxlength="200" placeholder="Kelime girin (en az 2 karakter)" />
            <select id="ara-limit" style="width:95px" title="Sonuç sınırı">
              <option value="5">5 sonuç</option>
              <option value="10" selected>10 sonuç</option>
              <option value="25">25 sonuç</option>
              <option value="50">50 sonuç</option>
            </select>
            <button class="btn btn-primary" onclick="ayetAra()">Ara</button>
          </div>
        </div>
        <div id="arama-sonucu"></div>

        <div class="studio-block" style="margin-top:24px">
          <h3>Sure &amp; Ayet Referansı ile Getir</h3>
          <div class="studio-desc">Örnek: Whus 1:1 için Sure 1, Ayet 1 girin.</div>
          <div class="field-row">
            <input id="ref-bolum" type="number" min="1" placeholder="Sure no" style="width:130px" />
            <input id="ref-ayet" type="number" min="1" placeholder="Ayet no" style="width:130px" />
            <button class="btn" onclick="referansGetir()">Ayet Getir</button>
          </div>
        </div>
        <div id="referans-sonucu"></div>
      </section>
    </main>
  </div>

  <!-- SVG Önizleme Modalı -->
  <div id="kart-modal" class="modal-backdrop" onclick="if(event.target===this) kartKapat()">
    <div class="modal-box">
      <div class="modal-head">
        <span id="kart-baslik">Whus Kart</span>
        <div class="verse-tools">
          <a id="kart-indir" class="btn" download="whus-ayet.svg" href="#">SVG İndir</a>
          <button class="btn" onclick="kartKapat()">Kapat</button>
        </div>
      </div>
      <img id="kart-img" alt="Ayet SVG Kartı" />
    </div>
  </div>

  <!-- Sure Silme Onay Modalı -->
  <div id="sil-modal" class="modal-backdrop" onclick="if(event.target===this) silModalKapat()">
    <div class="modal-box" style="max-width:480px">
      <div class="modal-head">
        <span>SURE SİLME ONAYI</span>
        <button class="btn" onclick="silModalKapat()">Kapat</button>
      </div>
      <p id="sil-modal-metin" style="margin:6px 0 18px;color:var(--ink)"></p>
      <div class="field-row" style="justify-content:flex-end">
        <button class="btn" onclick="silModalKapat()">Vazgeç</button>
        <button id="sil-modal-onay" class="btn btn-reject" style="background:var(--crimson);color:#fff;border-color:var(--crimson)">Evet, Ayetlerle Birlikte Sil</button>
      </div>
    </div>
  </div>

  <div id="toast" class="toast"></div>

  <script>
    function temaUygula(tema) {
      document.documentElement.setAttribute('data-theme', tema);
      localStorage.setItem('whus_theme', tema);
      const btn = document.getElementById('theme-btn');
      if (btn) btn.textContent = tema === 'dark' ? '☀ Açık Tema' : '☾ Koyu Tema';
    }
    function temaDegistir() {
      const mevcut = document.documentElement.getAttribute('data-theme') || 'dark';
      temaUygula(mevcut === 'dark' ? 'light' : 'dark');
    }
    temaUygula(localStorage.getItem('whus_theme') || 'dark');

    const keyInput = document.getElementById('api-key');
    keyInput.value = localStorage.getItem('whus_api_key') || '';
    keyInput.addEventListener('change', () => localStorage.setItem('whus_api_key', keyInput.value.trim()));

    let seciliBolumNo = null;
    let aktifSekme = 'kanon';
    let kokenListesi = [];
    const ayetOnbellegi = new Map();
    let toastTimer = null;

    function anahtarKutusuAc() {
      document.getElementById('key-box').classList.toggle('open');
    }

    function sekmeAc(ad) {
      aktifSekme = ad;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === ad));
      document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + ad));
    }

    function headers(json = true) {
      const h = {};
      if (json) h['Content-Type'] = 'application/json';
      if (keyInput.value.trim()) h['X-API-Key'] = keyInput.value.trim();
      return h;
    }

    function mesaj(txt, hata = false) {
      const el = document.getElementById('toast');
      el.textContent = txt;
      el.className = 'toast show' + (hata ? ' err' : '');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => el.classList.remove('show'), 3600);
    }

    function esc(s) {
      return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    }

    function ayetHtml(a, butonlar = '', ekstra = '') {
      ayetOnbellegi.set(a.id, a);
      const kartButon = a.durum === 'onayli' && a.ayet_no
        ? `<button class="btn-ghost" onclick="kartAc(${a.bolum_no}, ${a.ayet_no}, '${esc(a.ref)}')">Kartı Gör</button>`
        : '';
      return `
        <article class="verse-entry">
          <div class="verse-top">
            <div>
              <span class="verse-ref">${esc(a.ref || 'TASLAK · ' + a.id)}</span>
              <span class="verse-topic">${esc(a.konu)}</span>
            </div>
            <div class="verse-tools">
              ${kartButon}
              <button class="btn-ghost" onclick="kopyala('${esc(a.id)}')">Kopyala</button>
              ${butonlar}
            </div>
          </div>
          ${a.arapca ? `<div class="verse-ar">${esc(a.arapca)}</div>` : ''}
          ${a.okunus ? `<div class="verse-okunus">${esc(a.okunus)}</div>` : ''}
          <div class="verse-tr">${esc(a.turkce)}</div>
          ${a.ingilizce ? `<div class="verse-en">${esc(a.ingilizce)}</div>` : ''}
          ${ekstra}
        </article>
      `;
    }

    function taslakDuzenleyiciHtml(t) {
      const id = esc(t.id);
      return `
        <div id="edit-${id}" class="draft-editor">
          <label>Konu</label>
          <input id="edit-konu-${id}" value="${esc(t.konu)}" maxlength="300" style="width:100%" />
          <label>Türkçe</label>
          <textarea id="edit-tr-${id}" rows="2" maxlength="2000">${esc(t.turkce)}</textarea>
          <label>Arapça (harekeli)</label>
          <textarea id="edit-ar-${id}" rows="2" dir="rtl" maxlength="2000">${esc(t.arapca)}</textarea>
          <label>Okunuş</label>
          <input id="edit-ok-${id}" value="${esc(t.okunus)}" maxlength="2000" style="width:100%" />
          <label>İngilizce</label>
          <textarea id="edit-en-${id}" rows="2" maxlength="2000">${esc(t.ingilizce)}</textarea>
          <div class="field-row" style="margin-top:10px">
            <button id="btn-save-${id}" class="btn btn-primary" onclick="taslakKaydet('${id}')">Elle Değişiklikleri Kaydet</button>
            <button class="btn" onclick="duzenleyiciAc('${id}')">Kapat</button>
          </div>
          <div class="ai-polish-bar">
            <div class="nav-label" style="margin-bottom:6px">İma ve Dili Yapay Zekâ ile Geliştir</div>
            <div class="field-row">
              <input id="ai-not-${id}" class="grow" maxlength="500" placeholder="İsteğe bağlı yönlendirme (örn. imayı keskinleştir, daha cüretkâr yap)" />
              <button id="btn-ai-${id}" class="btn btn-primary" onclick="taslakAiDuzenle('${id}')">AI ile Geliştir</button>
            </div>
          </div>
        </div>
      `;
    }

    function duzenleyiciAc(id) {
      const el = document.getElementById('edit-' + id);
      if (el) el.classList.toggle('open');
    }

    function kartAc(bolumNo, ayetNo, ref) {
      const url = `/ayetler/${bolumNo}/${ayetNo}/kart.svg`;
      document.getElementById('kart-baslik').textContent = ref || `Whus ${bolumNo}:${ayetNo}`;
      document.getElementById('kart-img').src = url;
      document.getElementById('kart-indir').href = url;
      document.getElementById('kart-indir').download = `whus-${bolumNo}-${ayetNo}.svg`;
      document.getElementById('kart-modal').classList.add('open');
    }

    function kartKapat() {
      document.getElementById('kart-modal').classList.remove('open');
    }

    async function kopyala(id) {
      const a = ayetOnbellegi.get(id);
      if (!a) return;
      const metin = `${a.ref || 'Taslak'} (${a.konu})\n${a.arapca}\n${a.okunus}\n${a.turkce}\n${a.ingilizce}`;
      try {
        await navigator.clipboard.writeText(metin);
        mesaj('Ayet panoya kopyalandı.');
      } catch {
        mesaj('Panoya kopyalanamadı.', true);
      }
    }

    async function api(url, opts = {}) {
      const res = await fetch(url, opts);
      if (!res.ok) {
        let detail = res.statusText;
        try { detail = (await res.json()).detail || detail; } catch {}
        throw new Error(detail);
      }
      return res.status === 204 ? null : res.json();
    }

    async function yukle() {
      try {
        const s = await api('/saglik');
        document.getElementById('saglik-bilgi').textContent = `v${s.surum} · ${s.saglayici} · ${s.model}`;
      } catch {}

      try {
        const g = await api('/gunun-ayeti');
        document.getElementById('gunun-karti').style.display = 'block';
        document.getElementById('gunun-icerik').innerHTML = ayetHtml(g);
      } catch {
        document.getElementById('gunun-karti').style.display = 'none';
      }

      const bolumler = await api('/bolumler');
      const bl = document.getElementById('bolum-listesi');
      const sel = document.getElementById('secili-bolum');
      const elleSel = document.getElementById('elle-bolum');
      const cevirSel = document.getElementById('cevir-bolum');
      const oncekiCevir = cevirSel.value;
      if (!bolumler.length) {
        bl.innerHTML = '<div style="color:var(--muted);font-size:0.84rem;padding:6px 0">Henüz sure yok.</div>';
        sel.innerHTML = '<option value="">Önce sure oluşturun</option>';
        elleSel.innerHTML = '<option value="">Önce sure oluşturun</option>';
        cevirSel.innerHTML = '<option value="">Yeni Sure Oluştur</option>';
        seciliBolumNo = null;
        document.getElementById('bolum-detay').innerHTML =
          '<div class="empty-note">Kanonda henüz sure bulunmuyor. İlk sureyi açmak için Atölye sekmesine geçin.</div>';
      } else {
        if (!seciliBolumNo || !bolumler.some(b => b.no === seciliBolumNo)) seciliBolumNo = bolumler[0].no;
        bl.innerHTML = bolumler.map(b => `
          <button class="chapter-item ${b.no === seciliBolumNo ? 'active' : ''}" data-no="${b.no}" onclick="bolumSec(${b.no})">
            <span><span class="chapter-num">Sure ${b.no} ·</span>${esc(b.ad.turkce)}</span>
            <span class="chapter-count">${b.ayet_sayisi} ayet</span>
          </button>
        `).join('');
        const opsiyonlar = bolumler.map(b =>
          `<option value="${b.no}" ${b.no === seciliBolumNo ? 'selected' : ''}>Sure ${b.no}: ${esc(b.ad.turkce)} (${esc(b.ad.arapca)})</option>`
        ).join('');
        sel.innerHTML = opsiyonlar;
        elleSel.innerHTML = opsiyonlar;
        cevirSel.innerHTML = '<option value="">Yeni Sure Oluştur</option>' + bolumler.map(b =>
          `<option value="${b.no}" ${String(b.no) === oncekiCevir ? 'selected' : ''}>Mevcut: Sure ${b.no} · ${esc(b.ad.turkce)}</option>`
        ).join('');
        await bolumSec(seciliBolumNo, false);
      }

      if (!kokenListesi.length) {
        try {
          kokenListesi = await api('/koken');
          const kSel = document.getElementById('koken-sec');
          kSel.innerHTML = '<option value="">Kökenden bölüm seç (isteğe bağlı)…</option>' + kokenListesi.map((k, i) =>
            `<option value="${i}">${esc(k.baslik)}</option>`
          ).join('');
        } catch {}
      }

      const taslaklar = await api('/taslaklar');
      document.getElementById('taslak-sayac').textContent = String(taslaklar.length);
      const tl = document.getElementById('taslak-listesi');
      tl.innerHTML = taslaklar.length
        ? taslaklar.map(t => ayetHtml(t, `
            <button class="btn-ghost" onclick="duzenleyiciAc('${esc(t.id)}')">Düzenle</button>
            <button class="btn btn-approve" onclick="onayla('${esc(t.id)}')">Onayla</button>
            <button class="btn btn-reject" onclick="reddet('${esc(t.id)}')">Reddet</button>
          `, taslakDuzenleyiciHtml(t))).join('')
        : '<div class="empty-note">Onay bekleyen taslak yok.</div>';
    }

    async function bolumSec(no, guncelle = true) {
      seciliBolumNo = Number(no);
      const detay = await api(`/bolumler/${no}`);
      const ayetlerHtml = detay.ayetler.length
        ? detay.ayetler.map(a => ayetHtml(a)).join('')
        : '<div class="empty-note">Bu surede henüz onaylı ayet yok. Atölyeden yeni ayetler üretebilirsiniz.</div>';

      document.getElementById('bolum-detay').innerHTML = `
        <header class="chapter-header">
          <div class="chapter-header-top">
            <h2 class="chapter-title-tr">Sure ${detay.no} · ${esc(detay.ad.turkce)}</h2>
            <div class="chapter-title-ar">${esc(detay.ad.arapca)}</div>
          </div>
          <div class="chapter-meta">
            <span class="chapter-en">${esc(detay.ad.ingilizce)}</span>
            <span>· ${esc(detay.tema)}</span>
          </div>
          <div class="chapter-actions">
            <button class="btn" onclick="sureDuzenleAc()">Adı / Temayı Düzenle</button>
            <button class="btn btn-reject" onclick="sureSil(${detay.no}, '${esc(detay.ad.turkce)}')">Sureyi Sil</button>
          </div>
          <div id="sure-edit-box" class="chapter-edit">
            <label>Türkçe Sure Adı</label>
            <input id="sure-edit-tr" value="${esc(detay.ad.turkce)}" maxlength="200" style="width:100%" />
            <label>Arapça Sure Adı</label>
            <input id="sure-edit-ar" value="${esc(detay.ad.arapca)}" dir="rtl" maxlength="200" style="width:100%" />
            <label>İngilizce Sure Adı</label>
            <input id="sure-edit-en" value="${esc(detay.ad.ingilizce)}" maxlength="200" style="width:100%" />
            <label>Sure Teması</label>
            <textarea id="sure-edit-tema" rows="2" maxlength="500">${esc(detay.tema)}</textarea>
            <div class="field-row" style="margin-top:10px">
              <button id="btn-sure-kaydet" class="btn btn-primary" onclick="sureKaydet(${detay.no})">Değişiklikleri Kaydet</button>
              <button class="btn" onclick="sureDuzenleAc()">Vazgeç</button>
            </div>
          </div>
        </header>
        <div>${ayetlerHtml}</div>
      `;

      if (guncelle) {
        document.querySelectorAll('.chapter-item').forEach(btn =>
          btn.classList.toggle('active', Number(btn.dataset.no) === seciliBolumNo)
        );
        if (aktifSekme !== 'kanon') sekmeAc('kanon');
      }
    }

    function silModalKapat() {
      document.getElementById('sil-modal').classList.remove('open');
    }

    function sureDuzenleAc() {
      const box = document.getElementById('sure-edit-box');
      if (box) box.classList.toggle('open');
    }

    async function sureKaydet(no) {
      const btn = document.getElementById('btn-sure-kaydet');
      const turkce = document.getElementById('sure-edit-tr').value.trim();
      const arapca = document.getElementById('sure-edit-ar').value.trim();
      const ingilizce = document.getElementById('sure-edit-en').value.trim();
      const tema = document.getElementById('sure-edit-tema').value.trim();
      if (!turkce || !arapca || !ingilizce || !tema) {
        return mesaj('Sure adı (3 dilde) ve tema boş bırakılamaz.', true);
      }
      btn.disabled = true;
      try {
        await api(`/bolumler/${no}`, {
          method: 'PATCH',
          headers: headers(),
          body: JSON.stringify({ turkce, arapca, ingilizce, tema }),
        });
        mesaj(`Sure ${no} güncellendi.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function sureSil(no, ad, zorla = false) {
      const url = zorla ? `/bolumler/${no}?zorla=true` : `/bolumler/${no}`;
      try {
        const res = await fetch(url, { method: 'DELETE', headers: headers(false) });
        if (res.status === 409) {
          const veri = await res.json();
          const metin = `Sure ${no} (${ad}) içinde ${veri.onayli} onaylı ve ${veri.taslak} taslak ayet bulunuyor. Bu sureyi içindeki tüm ayetlerle birlikte silmek istediğine emin misin?`;
          document.getElementById('sil-modal-metin').textContent = metin;
          document.getElementById('sil-modal-onay').onclick = async () => {
            silModalKapat();
            await sureSil(no, ad, true);
          };
          document.getElementById('sil-modal').classList.add('open');
          return;
        }
        if (!res.ok) {
          let detail = res.statusText;
          try { detail = (await res.json()).detail || detail; } catch {}
          throw new Error(detail);
        }
        if (seciliBolumNo === no) seciliBolumNo = null;
        mesaj(`Sure ${no} (${ad}) silindi.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    function kokenDoldur() {
      const idx = document.getElementById('koken-sec').value;
      if (idx === '') return;
      const item = kokenListesi[Number(idx)];
      if (!item) return;
      document.getElementById('cevir-metin').value = item.metin;
      document.getElementById('cevir-konu').value = item.baslik;
      mesaj(`Köken bölümü yüklendi: ${item.baslik}`);
    }

    async function metniSureyeCevir() {
      const btn = document.getElementById('btn-cevir');
      const metin = document.getElementById('cevir-metin').value.trim();
      const agiz = document.getElementById('cevir-agiz').value;
      const bolumDeger = document.getElementById('cevir-bolum').value;
      const bolum_no = bolumDeger ? Number(bolumDeger) : null;
      const konu = document.getElementById('cevir-konu').value.trim() || null;
      const adet = Number(document.getElementById('cevir-adet').value || 4);
      if (metin.length < 10) return mesaj('Çevrilecek metin en az 10 karakter olmalıdır.', true);
      if (adet < 1 || adet > 12) return mesaj('Ayet sayısı 1 ile 12 arasında olmalıdır.', true);
      btn.disabled = true;
      mesaj('Metin seçilen ağızla sureye/ayetlere çevriliyor…');
      try {
        const r = await api('/sureye-cevir', {
          method: 'POST',
          headers: headers(),
          body: JSON.stringify({ metin, agiz, adet, bolum_no, konu }),
        });
        seciliBolumNo = r.bolum.no;
        mesaj(`Sure ${r.bolum.no} (${r.bolum.ad.turkce}) için ${r.uretilen.length} taslak ayet üretildi.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function bolumOlustur() {
      const btn = document.getElementById('btn-bolum');
      const tema = document.getElementById('yeni-tema').value.trim() || null;
      btn.disabled = true;
      mesaj('Yeni sure oluşturuluyor…');
      try {
        const b = await api('/bolumler', { method: 'POST', headers: headers(), body: JSON.stringify({ tema }) });
        document.getElementById('yeni-tema').value = '';
        seciliBolumNo = b.no;
        mesaj(`Sure ${b.no} (${b.ad.turkce}) oluşturuldu.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function ayetUret() {
      const btn = document.getElementById('btn-uret');
      const no = document.getElementById('secili-bolum').value;
      const konu = document.getElementById('ayet-konu').value.trim();
      const adet = Number(document.getElementById('ayet-adet').value || 1);
      if (!no) return mesaj('Önce bir sure oluşturun.', true);
      if (konu.length < 2) return mesaj('Konu en az 2 karakter olmalıdır.', true);
      if (adet < 1 || adet > 7) return mesaj('Ayet sayısı 1 ile 7 arasında olmalıdır.', true);
      btn.disabled = true;
      mesaj('Ayetler yazılıyor…');
      try {
        const r = await api(`/bolumler/${no}/ayetler`, { method: 'POST', headers: headers(), body: JSON.stringify({ konu, adet }) });
        mesaj(`${r.uretilen.length} taslak üretildi (${r.elenen} benzer elendi).`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function onayla(id) {
      try {
        const a = await api(`/taslaklar/${id}/onayla`, { method: 'POST', headers: headers(false) });
        mesaj(`${a.ref} kanona eklendi.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    async function reddet(id) {
      try {
        await api(`/taslaklar/${id}`, { method: 'DELETE', headers: headers(false) });
        mesaj('Taslak reddedildi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    async function elleAyetEkle(aiDuzenle) {
      const b1 = document.getElementById('btn-elle-kaydet');
      const b2 = document.getElementById('btn-elle-ai');
      const no = document.getElementById('elle-bolum').value;
      const konu = document.getElementById('elle-konu').value.trim();
      const turkce = document.getElementById('elle-turkce').value.trim();
      const arapca = document.getElementById('elle-arapca').value.trim();
      const okunus = document.getElementById('elle-okunus').value.trim();
      const ingilizce = document.getElementById('elle-ingilizce').value.trim();
      if (!no) return mesaj('Önce bir sure oluşturun.', true);
      if (konu.length < 2) return mesaj('Konu en az 2 karakter olmalıdır.', true);
      if (turkce.length < 2) return mesaj('Türkçe ayet metni en az 2 karakter olmalıdır.', true);
      b1.disabled = b2.disabled = true;
      mesaj(aiDuzenle ? 'İma ve dil yapay zekâ ile geliştiriliyor…' : 'Elle yazılan ayet kaydediliyor…');
      try {
        await api(`/bolumler/${no}/ayetler/elle`, {
          method: 'POST',
          headers: headers(),
          body: JSON.stringify({ konu, turkce, arapca, okunus, ingilizce, ai_duzenle: aiDuzenle }),
        });
        document.getElementById('elle-konu').value = '';
        document.getElementById('elle-turkce').value = '';
        document.getElementById('elle-arapca').value = '';
        document.getElementById('elle-okunus').value = '';
        document.getElementById('elle-ingilizce').value = '';
        mesaj(aiDuzenle ? 'Ayet AI ile geliştirilip taslaklara eklendi.' : 'Elle yazılan ayet taslaklara eklendi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { b1.disabled = b2.disabled = false; }
    }

    async function taslakKaydet(id) {
      const btn = document.getElementById('btn-save-' + id);
      const konu = document.getElementById('edit-konu-' + id).value.trim();
      const turkce = document.getElementById('edit-tr-' + id).value.trim();
      const arapca = document.getElementById('edit-ar-' + id).value.trim();
      const okunus = document.getElementById('edit-ok-' + id).value.trim();
      const ingilizce = document.getElementById('edit-en-' + id).value.trim();
      if (konu.length < 2 || turkce.length < 2) return mesaj('Konu ve Türkçe alanları en az 2 karakter olmalıdır.', true);
      btn.disabled = true;
      try {
        await api(`/taslaklar/${id}`, {
          method: 'PATCH',
          headers: headers(),
          body: JSON.stringify({ konu, turkce, arapca, okunus, ingilizce }),
        });
        mesaj('Taslak güncellendi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function taslakAiDuzenle(id) {
      const btn = document.getElementById('btn-ai-' + id);
      const yonerge = document.getElementById('ai-not-' + id).value.trim() || null;
      btn.disabled = true;
      mesaj('Taslağın iması ve dili geliştiriliyor…');
      try {
        await api(`/taslaklar/${id}/duzenle`, {
          method: 'POST',
          headers: headers(),
          body: JSON.stringify({ yonerge }),
        });
        mesaj('Taslağın iması ve dili güncellendi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function ayetAra() {
      const q = document.getElementById('ara-q').value.trim();
      const limit = Number(document.getElementById('ara-limit').value || 10);
      if (q.length < 2) return mesaj('Arama için en az 2 karakter girin.', true);
      try {
        const sonuc = await api(`/ayetler/ara?q=${encodeURIComponent(q)}&limit=${limit}`);
        document.getElementById('arama-sonucu').innerHTML = sonuc.length
          ? sonuc.map(a => ayetHtml(a)).join('')
          : '<div class="empty-note">Eşleşen onaylı ayet bulunamadı.</div>';
      } catch (e) { mesaj(e.message, true); }
    }

    async function referansGetir() {
      const b = Number(document.getElementById('ref-bolum').value);
      const a = Number(document.getElementById('ref-ayet').value);
      if (!b || !a) return mesaj('Sure ve ayet numarası girin.', true);
      try {
        const ayet = await api(`/ayetler/${b}/${a}`);
        document.getElementById('referans-sonucu').innerHTML = ayetHtml(ayet);
        mesaj(`${ayet.ref} getirildi.`);
      } catch (e) {
        document.getElementById('referans-sonucu').innerHTML = '';
        mesaj(e.message, true);
      }
    }

    document.getElementById('yeni-tema').addEventListener('keydown', e => { if (e.key === 'Enter') bolumOlustur(); });
    document.getElementById('ayet-konu').addEventListener('keydown', e => { if (e.key === 'Enter') ayetUret(); });
    document.getElementById('ara-q').addEventListener('keydown', e => { if (e.key === 'Enter') ayetAra(); });
    document.getElementById('ref-ayet').addEventListener('keydown', e => { if (e.key === 'Enter') referansGetir(); });

    yukle();
  </script>
</body>
</html>
"""
