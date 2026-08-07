
import os
import base64
import uvicorn
import pytz

from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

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

    header {
      background: #1a1a1a;
      border-bottom: 2px solid #ff4444;
      padding: 16px 24px;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    header h1 {
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 1px;
    }

    .dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: #444;
    }

    .dot.active { background: #44ff44; }

    .status-bar {
      background: #1a1a1a;
      padding: 10px 24px;
      display: flex;
      align-items: center;
      gap: 16px;
      font-size: 13px;
      color: #888;
      border-bottom: 1px solid #2a2a2a;
    }

    .badge {
      background: #2a2a2a;
      border-radius: 20px;
      padding: 4px 12px;
      font-size: 12px;
    }

    .badge.online {
      background: #1a3a1a;
      color: #44ff44;
    }

    #count-badge {
      background: #ff4444;
      color: #fff;
      border-radius: 20px;
      padding: 4px 12px;
      font-size: 12px;
      font-weight: 700;
    }

    main {
      padding: 24px;
      max-width: 1200px;
      margin: 0 auto;
    }

    .section-title {
      font-size: 13px;
      color: #666;
      text-transform: uppercase;
      letter-spacing: 2px;
      margin-bottom: 16px;
    }

    #latest-card {
      background: #1a1a1a;
      border: 1px solid #2a2a2a;
      border-radius: 12px;
      overflow: hidden;
      display: flex;
      align-items: center;
      min-height: 200px;
    }

    #latest-img-wrap {
      width: 320px;
      min-width: 320px;
      background: #111;
      display: flex;
      align-items: center;
      justify-content: center;
      height: 240px;
    }

    #latest-img {
      max-width: 100%;
      max-height: 100%;
      display: none;
    }

    .no-photo {
      text-align: center;
      color: #444;
    }

    #latest-info {
      padding: 24px;
      flex: 1;
    }

    #latest-label {
      font-size: 22px;
      font-weight: 700;
      color: #ff4444;
      margin-bottom: 8px;
    }

    #latest-db {
      font-size: 28px;
      font-weight: 700;
      color: #44ff44;
      margin-bottom: 8px;
    }

    #latest-time {
      font-size: 14px;
      color: #888;
      margin-bottom: 16px;
    }

    #latest-size {
      font-size: 13px;
      color: #666;
      background: #2a2a2a;
      display: inline-block;
      padding: 4px 10px;
      border-radius: 6px;
    }

    #grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 16px;
    }

    .card {
      background: #1a1a1a;
      border: 1px solid #2a2a2a;
      border-radius: 10px;
      overflow: hidden;
    }

    .card img {
      width: 100%;
      height: 150px;
      object-fit: cover;
      display: block;
      background: #111;
    }

    .card-info {
      padding: 10px 12px;
    }

    .card-db {
      color: #44ff44;
      font-weight: 700;
      margin-bottom: 4px;
    }

    .card-time {
      font-size: 12px;
      color: #888;
    }

    .empty-grid {
      color: #444;
      font-size: 14px;
      padding: 20px 0;
    }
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

  <section style="margin-bottom:32px;">
    <p class="section-title">📸 Foto Terbaru</p>

    <div id="latest-card">

      <div id="latest-img-wrap">
        <div class="no-photo" id="no-photo-placeholder">
          <div style="font-size:48px; margin-bottom:8px;">📷</div>
          <p>Menunggu foto...</p>
        </div>

        <img id="latest-img" alt="Foto terbaru">
      </div>

      <div id="latest-info">
        <div id="latest-label">Belum ada deteksi</div>
        <div id="latest-db">-- dB</div>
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

<script>

let lastCount = 0;

async function poll() {

  try {

    const res = await fetch('/photos');
    const photos = await res.json();

    document.getElementById('ws-badge').textContent =
      '● Server Terhubung';

    document.getElementById('ws-badge').className =
      'badge online';

    document.getElementById('dot').className =
      'dot active';

    if (photos.length !== lastCount) {

      lastCount = photos.length;

      renderAll(photos);
    }

    document.getElementById('count-badge').textContent =
      photos.length + ' Deteksi';

    if (photos.length > 0) {

      document.getElementById('last-update').textContent =
        'Update: ' + photos[0].timestamp;
    }

  } catch(e) {

    document.getElementById('ws-badge').textContent =
      '● Server Terputus';

    document.getElementById('ws-badge').className =
      'badge';

    document.getElementById('dot').className =
      'dot';
  }

  setTimeout(poll, 2000);
}

function renderAll(photos) {

  if (photos.length === 0) return;

  const latest = photos[0];

  const latestImg = document.getElementById('latest-img');

  document.getElementById('no-photo-placeholder').style.display =
    'none';

  latestImg.src =
    'data:image/jpeg;base64,' + latest.image;

  latestImg.style.display =
    'block';

  document.getElementById('latest-label').textContent =
    '🚨 Knalpot Terdeteksi!';

  document.getElementById('latest-db').textContent =
    latest.db + ' dB';

  document.getElementById('latest-time').textContent =
    '🕐 ' + latest.timestamp;

  document.getElementById('latest-size').textContent =
    latest.size + ' bytes';

  const grid = document.getElementById('grid');

  if (photos.length <= 1) {

    grid.innerHTML =
      '<p class="empty-grid">Belum ada riwayat sebelumnya.</p>';

    return;
  }

  grid.innerHTML = photos.slice(1).map((p) => `

    <div class="card">

      <img src="data:image/jpeg;base64,${p.image}" alt="Deteksi">

      <div class="card-info">

        <div class="card-db">🔊 ${p.db} dB</div>

        <div class="card-time">🕐 ${p.timestamp}</div>

      </div>

    </div>

  `).join('');
}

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
async def upload(
    file: UploadFile = File(...),
    db: float = Form(...)
):

    image_bytes = await file.read()

    size = len(image_bytes)

    wib = pytz.timezone("Asia/Jakarta")

    timestamp = datetime.now(wib).strftime("%d/%m/%Y %H:%M:%S")

    print(
        f"[UPLOAD] {db:.1f} dB | "
        f"{size} bytes @ {timestamp}"
    )

    b64 = base64.b64encode(image_bytes).decode("utf-8")

    photos.insert(0, {
        "image": b64,
        "timestamp": timestamp,
        "size": size,
        "db": round(db, 1)
    })

    return {
        "status": "ok",
        "db": round(db, 1),
        "size": size,
        "timestamp": timestamp
    }

if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080)),
        log_level="info"
    )

