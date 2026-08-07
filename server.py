import os

import base64
import uvicorn

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from datetime import datetime
import pytz
import pytz

app = FastAPI()

# Simpan foto di memory
photos = []

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Deteksi Knalpot</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { background: #0f0f0f; color: #fff; font-family: 'Segoe UI', sans-serif; min-height: 100vh; }
    header { background: #1a1a1a; border-bottom: 2px solid #ff4444; padding: 16px 24px; display: flex; align-items: center; gap: 12px; }
    header h1 { font-size: 20px; font-weight: 700; letter-spacing: 1px; }
    .dot { width: 12px; height: 12px; border-radius: 50%; background: #444; transition: background 0.3s; }
    .dot.active { background: #44ff44; }
    .status-bar { background: #1a1a1a; padding: 10px 24px; display: flex; align-items: center; gap: 16px; font-size: 13px; color: #888; border-bottom: 1px solid #2a2a2a; }
    .badge { background: #2a2a2a; border-radius: 20px; padding: 4px 12px; font-size: 12px; }
    .badge.online { background: #1a3a1a; color: #44ff44; }
    #count-badge { background: #ff4444; color: #fff; border-radius: 20px; padding: 4px 12px; font-size: 12px; font-weight: 700; }
    main { padding: 24px; max-width: 1200px; margin: 0 auto; }
    .section-title { font-size: 13px; color: #666; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 16px; }
    #latest-section { margin-bottom: 32px; }
    #latest-card { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px; overflow: hidden; display: flex; align-items: center; min-height: 200px; transition: border-color 0.3s, box-shadow 0.3s; }
    #latest-card.new-photo { border-color: #ff4444; box-shadow: 0 0 20px rgba(255,68,68,0.3); }
    #latest-img-wrap { width: 320px; min-width: 320px; background: #111; display: flex; align-items: center; justify-content: center; height: 240px; }
    #latest-img { max-width: 100%; max-height: 100%; display: none; }
    .no-photo { text-align: center; color: #444; }
    .no-photo .icon { font-size: 48px; margin-bottom: 8px; }
    .no-photo p { font-size: 13px; }
    #latest-info { padding: 24px; flex: 1; }
    #latest-label { font-size: 22px; font-weight: 700; color: #ff4444; margin-bottom: 8px; }
    #latest-time { font-size: 14px; color: #888; margin-bottom: 16px; }
    #latest-size { font-size: 13px; color: #666; background: #2a2a2a; display: inline-block; padding: 4px 10px; border-radius: 6px; }
    #grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }
    .card { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; overflow: hidden; transition: transform 0.2s, border-color 0.2s; cursor: pointer; }
    .card:hover { transform: translateY(-2px); border-color: #ff4444; }
    .card img { width: 100%; height: 150px; object-fit: cover; display: block; background: #111; }
    .card-info { padding: 10px 12px; }
    .card-time { font-size: 12px; color: #888; }
    .card-size { font-size: 11px; color: #555; margin-top: 2px; }
    #modal { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.9); z-index: 100; align-items: center; justify-content: center; }
    #modal.show { display: flex; }
    #modal img { max-width: 90vw; max-height: 90vh; border-radius: 8px; border: 2px solid #ff4444; }
    #modal-close { position: absolute; top: 20px; right: 24px; font-size: 32px; cursor: pointer; color: #fff; }
    #alert { position: fixed; top: 80px; right: 24px; background: #ff4444; color: #fff; padding: 12px 20px; border-radius: 10px; font-weight: 700; font-size: 14px; opacity: 0; transform: translateX(40px); transition: all 0.3s; z-index: 50; }
    #alert.show { opacity: 1; transform: translateX(0); }
    .empty-grid { color: #444; font-size: 14px; padding: 20px 0; }
  </style>
</head>
<body>
<header>
  <div class="dot" id="dot"></div>
  <h1>🚗 DETEKSI KNALPOT</h1>
</header>
<div class="status-bar">
  <span id="ws-badge" class="badge">● Menghubungkan...</span>
  <span id="count-badge">0 Deteksi</span>
  <span id="last-update" style="margin-left:auto">Menunggu data...</span>
</div>
<main>
  <section id="latest-section">
    <p class="section-title">📸 Foto Terbaru</p>
    <div id="latest-card">
      <div id="latest-img-wrap">
        <div class="no-photo" id="no-photo-placeholder">
          <div class="icon">📷</div>
          <p>Menunggu foto...</p>
        </div>
        <img id="latest-img" alt="Foto terbaru">
      </div>
      <div id="latest-info">
        <div id="latest-label">Belum ada deteksi</div>
        <div id="latest-time">—</div>
        <div id="latest-size"></div>
      </div>
    </div>
  </section>
  <section>
    <p class="section-title">🗂 Riwayat Deteksi</p>
    <div id="grid"><p class="empty-grid">Belum ada riwayat.</p></div>
  </section>
</main>
<div id="modal">
  <span id="modal-close">✕</span>
  <img id="modal-img" src="" alt="Preview">
</div>
<div id="alert">⚠️ KNALPOT TERDETEKSI!</div>
<script>
  let lastCount = 0;

  async function poll() {
    try {
      const res = await fetch('/photos');
      const photos = await res.json();

      document.getElementById('ws-badge').textContent = '● Server Terhubung';
      document.getElementById('ws-badge').className = 'badge online';
      document.getElementById('dot').className = 'dot active';

      if (photos.length > lastCount) {
        const newPhotos = photos.slice(lastCount);
        newPhotos.forEach(() => showAlert());
        lastCount = photos.length;
        renderAll(photos);
      }

      document.getElementById('count-badge').textContent = photos.length + ' Deteksi';
      if (photos.length > 0) {
        document.getElementById('last-update').textContent = 'Update: ' + photos[0].timestamp;
      }
    } catch(e) {
      document.getElementById('ws-badge').textContent = '● Server Terputus';
      document.getElementById('ws-badge').className = 'badge';
      document.getElementById('dot').className = 'dot';
    }
    setTimeout(poll, 2000);
  }

  function renderAll(photos) {
    if (photos.length === 0) return;
    const latest = photos[0];
    const latestImg = document.getElementById('latest-img');
    document.getElementById('no-photo-placeholder').style.display = 'none';
    latestImg.src = 'data:image/jpeg;base64,' + latest.image;
    latestImg.style.display = 'block';
    document.getElementById('latest-label').textContent = '🚨 Knalpot Terdeteksi!';
    document.getElementById('latest-time').textContent = '🕐 ' + latest.timestamp;
    document.getElementById('latest-size').textContent = latest.size + ' bytes';
    const card = document.getElementById('latest-card');
    card.classList.add('new-photo');
    setTimeout(() => card.classList.remove('new-photo'), 3000);

    const grid = document.getElementById('grid');
    if (photos.length <= 1) {
      grid.innerHTML = '<p class="empty-grid">Belum ada riwayat sebelumnya.</p>';
      return;
    }
    grid.innerHTML = photos.slice(1).map((p, i) => `
      <div class="card" onclick="openModal('${p.image}')">
        <img src="data:image/jpeg;base64,${p.image}" alt="Deteksi ${i+1}">
        <div class="card-info">
          <div class="card-time">🕐 ${p.timestamp}</div>
          <div class="card-size">${p.size} bytes</div>
        </div>
      </div>
    `).join('');
  }

  function showAlert() {
    const a = document.getElementById('alert');
    a.classList.add('show');
    setTimeout(() => a.classList.remove('show'), 3000);
  }

  function openModal(b64) {
    document.getElementById('modal-img').src = 'data:image/jpeg;base64,' + b64;
    document.getElementById('modal').classList.add('show');
  }

  document.getElementById('modal-close').onclick = () => document.getElementById('modal').classList.remove('show');
  document.getElementById('modal').onclick = (e) => { if (e.target === document.getElementById('modal')) document.getElementById('modal').classList.remove('show'); };

  poll();
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML

@app.get("/photos")
async def get_photos():
    return JSONResponse(photos)

@app.post("/upload")
async def upload(request: Request):
    body = await request.body()
    size = len(body)
    wib = pytz.timezone("Asia/Jakarta")
    timestamp = datetime.now(wib).strftime("%d/%m/%Y %H:%M:%S")
    print(f"[UPLOAD] Foto diterima: {size} bytes @ {timestamp}")
    b64 = base64.b64encode(body).decode("utf-8")
    photos.insert(0, {"image": b64, "timestamp": timestamp, "size": size})
    return {"status": "ok", "size": size, "timestamp": timestamp}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), log_level="info")
