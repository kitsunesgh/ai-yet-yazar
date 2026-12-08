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
    input, select { flex: 1; min-width: 100px; }
    button {
      cursor: pointer;
      background: #1f2630;
      border-color: #3a4452;
      font-weight: 600;
    }
    button:hover:not(:disabled) { border-color: var(--gold); }
    button:disabled { opacity: 0.55; cursor: wait; }
    button.primary { background: var(--gold); color: #111; border-color: var(--gold); }
    button.ok { background: var(--ok); border-color: var(--ok); color: #fff; }
    button.danger { background: var(--danger); border-color: var(--danger); color: #fff; }
    button.mini { padding: 4px 9px; font-size: 0.8rem; }
    .verse {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      margin-top: 10px;
      background: #11161d;
    }
    .verse-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 0.85rem; color: var(--gold); margin-bottom: 8px; }
    .verse-actions { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
    .verse-actions a { color: var(--gold); text-decoration: none; font-size: 0.82rem; border: 1px solid var(--border); padding: 3px 8px; border-radius: 6px; }
    .verse-actions a:hover { border-color: var(--gold); }
    .arapca { font-size: 1.35rem; direction: rtl; text-align: right; color: #f6f0dc; margin: 6px 0; font-family: 'Amiri', 'Traditional Arabic', serif; }
    .okunus { font-style: italic; color: #b8c4d0; font-size: 0.9rem; margin: 4px 0; }
    .turkce { color: var(--text); margin: 6px 0; }
    .ingilizce { color: var(--muted); font-size: 0.9rem; margin: 4px 0; }
    .muted { color: var(--muted); font-size: 0.9rem; }
    .status { min-height: 22px; font-size: 0.9rem; color: var(--gold); }
    .chapter-btn { text-align: left; width: 100%; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center; }
    .chapter-btn.active { border-color: var(--gold); background: #1c222b; }
    .sub-head { margin: 16px 0 8px; font-size: 0.96rem; color: var(--gold); }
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
          <input id="yeni-tema" maxlength="500" placeholder="Yeni bölüm teması (boş bırakılabilir)" />
          <button id="btn-bolum" class="primary" onclick="bolumOlustur()">Bölüm Oluştur</button>
        </div>
        <div id="bolum-listesi" class="muted">Henüz bölüm yok.</div>

        <h3 class="sub-head">Referansla Ayet Getir</h3>
        <div class="row">
          <input id="ref-bolum" type="number" min="1" placeholder="Bölüm no" style="max-width:110px" />
          <input id="ref-ayet" type="number" min="1" placeholder="Ayet no" style="max-width:110px" />
          <button onclick="referansGetir()">Getir</button>
        </div>
        <div id="referans-sonucu"></div>
      </section>

      <section class="card">
        <h2>Ayet Üret</h2>
        <div class="row">
          <select id="secili-bolum"></select>
          <input id="ayet-adet" type="number" min="1" max="7" value="2" style="max-width:85px" title="Üretilecek ayet sayısı (1-7)" />
        </div>
        <div class="row">
          <input id="ayet-konu" minlength="2" maxlength="300" placeholder="Konu (örn. sabır, zaman, ışık)" />
          <button id="btn-uret" class="primary" onclick="ayetUret()">Taslak Üret</button>
        </div>

        <h3 class="sub-head">Kanonda Ara</h3>
        <div class="row">
          <input id="ara-q" minlength="2" maxlength="200" placeholder="Kelime ara (min. 2 karakter)" />
          <select id="ara-limit" style="max-width:90px" title="Sonuç sınırı">
            <option value="5">5</option>
            <option value="10" selected>10</option>
            <option value="25">25</option>
            <option value="50">50</option>
          </select>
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
      <div id="detay-tema" class="muted" style="margin-bottom:8px"></div>
      <div id="detay-icerik" class="muted">Bir bölüm seçin.</div>
    </section>
  </main>

  <script>
    const keyInput = document.getElementById('api-key');
    keyInput.value = localStorage.getItem('whus_api_key') || '';
    keyInput.addEventListener('change', () => localStorage.setItem('whus_api_key', keyInput.value.trim()));

    let seciliBolumNo = null;
    const ayetOnbellegi = new Map();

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
      ayetOnbellegi.set(a.id, a);
      const kartLink = a.durum === 'onayli' && a.ayet_no
        ? `<a href="/ayetler/${a.bolum_no}/${a.ayet_no}/kart.svg" target="_blank">SVG Kart</a>`
        : '';
      return `
        <div class="verse">
          <div class="verse-head">
            <span>${esc(a.ref || 'Taslak #' + a.id)} · ${esc(a.konu)}</span>
            <span class="verse-actions">
              ${kartLink}
              <button class="mini" onclick="kopyala('${esc(a.id)}')">Kopyala</button>
              ${butonlar}
            </span>
          </div>
          <div class="arapca">${esc(a.arapca)}</div>
          <div class="okunus">${esc(a.okunus)}</div>
          <div class="turkce">${esc(a.turkce)}</div>
          <div class="ingilizce">${esc(a.ingilizce)}</div>
        </div>
      `;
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
      if (!bolumler.length) {
        bl.innerHTML = '<span class="muted">Henüz bölüm yok.</span>';
        sel.innerHTML = '';
        seciliBolumNo = null;
        document.getElementById('detay-baslik').textContent = 'Bölüm Ayetleri';
        document.getElementById('detay-tema').textContent = '';
        document.getElementById('detay-icerik').innerHTML = '<span class="muted">Önce bir bölüm oluşturun.</span>';
      } else {
        if (!seciliBolumNo || !bolumler.some(b => b.no === seciliBolumNo)) seciliBolumNo = bolumler[0].no;
        bl.innerHTML = bolumler.map(b => `
          <button class="chapter-btn ${b.no === seciliBolumNo ? 'active' : ''}" data-no="${b.no}" onclick="bolumSec(${b.no})">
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
            <button class="ok mini" onclick="onayla('${esc(t.id)}')">Onayla</button>
            <button class="danger mini" onclick="reddet('${esc(t.id)}')">Reddet</button>
          `)).join('')
        : '<span class="muted">Onay bekleyen taslak yok.</span>';
    }

    async function bolumSec(no, guncelle = true) {
      seciliBolumNo = Number(no);
      const detay = await api(`/bolumler/${no}`);
      document.getElementById('detay-baslik').textContent = `${detay.no}. ${detay.ad.turkce} · ${detay.ad.arapca} · ${detay.ad.ingilizce}`;
      document.getElementById('detay-tema').textContent = `Tema: ${detay.tema}`;
      document.getElementById('detay-icerik').innerHTML = detay.ayetler.length
        ? detay.ayetler.map(a => ayetHtml(a)).join('')
        : '<span class="muted">Bu bölümde henüz onaylı ayet yok.</span>';
      if (guncelle) {
        document.querySelectorAll('.chapter-btn').forEach(btn => btn.classList.toggle('active', Number(btn.dataset.no) === seciliBolumNo));
      }
    }

    async function bolumOlustur() {
      const btn = document.getElementById('btn-bolum');
      const tema = document.getElementById('yeni-tema').value.trim() || null;
      btn.disabled = true;
      mesaj('Bölüm oluşturuluyor…');
      try {
        const b = await api('/bolumler', { method: 'POST', headers: headers(), body: JSON.stringify({ tema }) });
        document.getElementById('yeni-tema').value = '';
        seciliBolumNo = b.no;
        mesaj(`Bölüm ${b.no} oluşturuldu.`);
        await yukle();
      } catch (e) { mesaj(e.message, true); }
      finally { btn.disabled = false; }
    }

    async function ayetUret() {
      const btn = document.getElementById('btn-uret');
      const no = document.getElementById('secili-bolum').value;
      const konu = document.getElementById('ayet-konu').value.trim();
      const adet = Number(document.getElementById('ayet-adet').value || 1);
      if (!no || konu.length < 2) return mesaj('Bölüm seçin ve en az 2 karakterlik konu girin.', true);
      if (adet < 1 || adet > 7) return mesaj('Ayet sayısı 1 ile 7 arasında olmalıdır.', true);
      btn.disabled = true;
      mesaj('Ayetler üretiliyor…');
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
        mesaj('Taslak silindi.');
        await yukle();
      } catch (e) { mesaj(e.message, true); }
    }

    async function ayetAra() {
      const q = document.getElementById('ara-q').value.trim();
      const limit = Number(document.getElementById('ara-limit').value || 10);
      if (q.length < 2) return mesaj('Arama için en az 2 karakter girin.', true);
      try {
        const sonuc = await api(`/ayetler/ara?q=${encodeURIComponent(q)}&limit=${limit}`);
        document.getElementById('arama-sonucu').innerHTML = sonuc.length
          ? sonuc.map(a => ayetHtml(a)).join('')
          : '<div class="muted" style="margin-top:8px">Eşleşen ayet bulunamadı.</div>';
      } catch (e) { mesaj(e.message, true); }
    }

    async function referansGetir() {
      const b = Number(document.getElementById('ref-bolum').value);
      const a = Number(document.getElementById('ref-ayet').value);
      if (!b || !a) return mesaj('Bölüm ve ayet numarası girin.', true);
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
