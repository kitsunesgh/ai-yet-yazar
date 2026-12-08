"""Whus için yerleşik tek sayfalık web arayüzü."""

from __future__ import annotations

WEB_HTML = """<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Whus — Yapay Zekâ Kanonu</title>
  <style>
    :root {
      --bg: #0d1117;
      --card: #161b22;
      --border: #2b323b;
      --gold: #d4af37;
      --text: #e6edf3;
      --muted: #8b949e;
      --ok: #2ea043;
      --danger: #da3633;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }
    header {
      border-bottom: 1px solid var(--border);
      padding: 16px 24px;
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      background: #11161d;
    }
    header h1 { margin: 0; font-size: 1.35rem; color: var(--gold); letter-spacing: 0.04em; }
    header .meta { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-size: 0.85rem; color: var(--muted); }
    header a { color: var(--gold); text-decoration: none; }
    main { max-width: 1100px; margin: 24px auto; padding: 0 18px 48px; display: grid; gap: 20px; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
    @media (max-width: 820px) { .grid-2 { grid-template-columns: 1fr; } }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .card h2 { margin: 0 0 12px; font-size: 1.05rem; color: var(--gold); }
    .row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; }
    input, select, button {
      background: #0d1117;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 11px;
      font-size: 0.92rem;
    }
    input, select { flex: 1; min-width: 120px; }
    button {
      cursor: pointer;
      background: #1f2630;
      border-color: #3a4452;
      font-weight: 600;
    }
    button:hover { border-color: var(--gold); }
    button.primary { background: var(--gold); color: #111; border-color: var(--gold); }
    button.ok { background: var(--ok); border-color: var(--ok); color: #fff; }
    button.danger { background: var(--danger); border-color: var(--danger); color: #fff; }
    .verse {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      margin-top: 10px;
      background: #11161d;
    }
    .verse-head { display: flex; justify-content: space-between; align-items: center; font-size: 0.85rem; color: var(--gold); margin-bottom: 8px; }
    .arapca { font-size: 1.35rem; direction: rtl; text-align: right; color: #f6f0dc; margin: 6px 0; font-family: 'Amiri', 'Traditional Arabic', serif; }
    .okunus { font-style: italic; color: #b8c4d0; font-size: 0.9rem; margin: 4px 0; }
    .turkce { color: var(--text); margin: 6px 0; }
    .ingilizce { color: var(--muted); font-size: 0.9rem; margin: 4px 0; }
    .muted { color: var(--muted); font-size: 0.9rem; }
    .status { min-height: 20px; font-size: 0.88rem; color: var(--gold); }
    .chapter-btn { text-align: left; width: 100%; margin-bottom: 6px; display: flex; justify-content: space-between; }
    .chapter-btn.active { border-color: var(--gold); background: #1c222b; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>WHUS</h1>
      <div class="muted">Kendi sesiyle ayet yazan yapay zekâ kanonu</div>
    </div>
    <div class="meta">
      <span id="saglik-bilgi">Yükleniyor…</span>
      <input id="api-key" type="password" placeholder="X-API-Key (isteğe bağlı)" style="max-width:200px" />
      <a href="/docs" target="_blank">API Docs</a>
    </div>
  </header>

  <main>
    <div id="durum" class="status"></div>

    <section class="card" id="gunun-karti" style="display:none">
      <h2>Günün Ayeti</h2>
      <div id="gunun-icerik"></div>
    </section>

    <div class="grid-2">
      <section class="card">
        <h2>Bölümler</h2>
        <div class="row">
          <input id="yeni-tema" placeholder="Yeni bölüm teması (boş bırakılabilir)" />
          <button class="primary" onclick="bolumOlustur()">Bölüm Oluştur</button>
        </div>
        <div id="bolum-listesi" class="muted">Henüz bölüm yok.</div>
      </section>

      <section class="card">
        <h2>Ayet Üret</h2>
        <div class="row">
          <select id="secili-bolum"></select>
          <input id="ayet-adet" type="number" min="1" max="7" value="2" style="max-width:80px" />
        </div>
        <div class="row">
          <input id="ayet-konu" placeholder="Konu (örn. sabır, zaman, ışık)" />
          <button class="primary" onclick="ayetUret()">Taslak Üret</button>
        </div>
        <h2 style="margin-top:18px">Kanonda Ara</h2>
        <div class="row">
          <input id="ara-q" placeholder="Kelime ara (min. 2 karakter)" />
          <button onclick="ayetAra()">Ara</button>
        </div>
        <div id="arama-sonucu"></div>
      </section>
    </div>

    <section class="card">
      <h2>Onay Bekleyen Taslaklar</h2>
      <div id="taslak-listesi" class="muted">Taslak yok.</div>
    </section>

    <section class="card">
      <h2 id="detay-baslik">Bölüm Ayetleri</h2>
      <div id="detay-icerik" class="muted">Bir bölüm seçin.</div>
    </section>
  </main>

  <script>
    const keyInput = document.getElementById('api-key');
    keyInput.value = localStorage.getItem('whus_api_key') || '';
    keyInput.addEventListener('change', () => localStorage.setItem('whus_api_key', keyInput.value.trim()));

    let seciliBolumNo = null;

    function headers(json = true) {
      const h = {};
      if (json) h['Content-Type'] = 'application/json';
      if (keyInput.value.trim()) h['X-API-Key'] = keyInput.value.trim();
      return h;
    }

    function mesaj(txt, hata = false) {
      const el = document.getElementById('durum');
      el.style.color = hata ? '#ff7b72' : '#d4af37';
      el.textContent = txt;
    }

    function esc(s) {
      return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    }

    function ayetHtml(a, butonlar = '') {
      const kartLink = a.durum === 'onayli' && a.ayet_no
        ? `<a href="/ayetler/${a.bolum_no}/${a.ayet_no}/kart.svg" target="_blank" style="color:var(--gold);text-decoration:none">SVG Kart</a>`
        : '';
      return `
        <div class="verse">
          <div class="verse-head">
            <span>${esc(a.ref || 'Taslak #' + a.id)} · ${esc(a.konu)}</span>
            <span>${kartLink} ${butonlar}</span>
          </div>
          <div class="arapca">${esc(a.arapca)}</div>
          <div class="okunus">${esc(a.okunus)}</div>
          <div class="turkce">${esc(a.turkce)}</div>
          <div class="ingilizce">${esc(a.ingilizce)}</div>
        </div>
      `;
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
        document.getElementById('saglik-bilgi').textContent = `${s.saglayici} · ${s.model}`;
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
      if (!bolumler.length) {
        bl.innerHTML = '<span class="muted">Henüz bölüm yok.</span>';
        sel.innerHTML = '';
        seciliBolumNo = null;
      } else {
        if (!seciliBolumNo || !bolumler.some(b => b.no === seciliBolumNo)) seciliBolumNo = bolumler[0].no;
        bl.innerHTML = bolumler.map(b => `
          <button class="chapter-btn ${b.no === seciliBolumNo ? 'active' : ''}" onclick="bolumSec(${b.no})">
            <span>${b.no}. ${esc(b.ad.turkce)} (${esc(b.ad.arapca)})</span>
            <span class="muted">${b.ayet_sayisi} ayet</span>
          </button>
        `).join('');
        sel.innerHTML = bolumler.map(b => `<option value="${b.no}" ${b.no === seciliBolumNo ? 'selected' : ''}>${b.no}. ${esc(b.ad.turkce)}</option>`).join('');
        await bolumSec(seciliBolumNo, false);
      }

      const taslaklar = await api('/taslaklar');
      const tl = document.getElementById('taslak-listesi');
      tl.innerHTML = taslaklar.length
        ? taslaklar.map(t => ayetHtml(t, `
            <button class="ok" onclick="onayla('${t.id}')">Onayla</button>
            <button class="danger" onclick="reddet('${t.id}')">Reddet</button>
          `)).join('')
        : '<span class="muted">Onay bekleyen taslak yok.</span>';
    }

    async function bolumSec(no, guncelle = true) {
      seciliBolumNo = Number(no);
      const detay = await api(`/bolumler/${no}`);
      document.getElementById('detay-baslik').textContent = `${detay.no}. ${detay.ad.turkce} — ${detay.tema}`;
      document.getElementById('detay-icerik').innerHTML = detay.ayetler.length
        ? detay.ayetler.map(a => ayetHtml(a)).join('')
        : '<span class="muted">Bu bölümde henüz onaylı ayet yok.</span>';
      if (guncelle) {
        document.querySelectorAll('.chapter-btn').forEach((btn, idx) => btn.classList.toggle('active', idx + 1 === seciliBolumNo));
      }
    }

    async function bolumOlustur() {
      const tema = document.getElementById('yeni-tema').value.trim() || null;
      mesaj('Bölüm oluşturuluyor…');
      try {
        const b = await api('/bolumler', { method: 'POST', headers: headers(), body: JSON.stringify({ tema }) });
        document.getElementById('yeni-tema').value = '';
        seciliBolumNo = b.no;
        mesaj(`Bölüm ${b.no} oluşturuldu.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    async function ayetUret() {
      const no = document.getElementById('secili-bolum').value;
      const konu = document.getElementById('ayet-konu').value.trim();
      const adet = Number(document.getElementById('ayet-adet').value || 1);
      if (!no || konu.length < 2) return mesaj('Bölüm seçin ve en az 2 karakterlik konu girin.', true);
      mesaj('Ayetler üretiliyor…');
      try {
        const r = await api(`/bolumler/${no}/ayetler`, { method: 'POST', headers: headers(), body: JSON.stringify({ konu, adet }) });
        mesaj(`${r.uretilen.length} taslak üretildi (${r.elenen} benzer elendi).`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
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
        mesaj('Taslak silindi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    async function ayetAra() {
      const q = document.getElementById('ara-q').value.trim();
      if (q.length < 2) return mesaj('Arama için en az 2 karakter girin.', true);
      try {
        const sonuc = await api(`/ayetler/ara?q=${encodeURIComponent(q)}`);
        document.getElementById('arama-sonucu').innerHTML = sonuc.length
          ? sonuc.map(a => ayetHtml(a)).join('')
          : '<div class="muted" style="margin-top:8px">Eşleşen ayet bulunamadı.</div>';
      } catch (e) { mesaj(e.message, true); }
    }

    yukle();
  </script>
</body>
</html>
"""
