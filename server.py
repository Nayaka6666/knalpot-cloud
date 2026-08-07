
import os
import json
import base64
import uvicorn
import pytz

from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

DATA_FILE = "photos.json"

# ==========================================
# LOAD DATA
# ==========================================
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        photos = json.load(f)
else:
    photos = []

# ==========================================
# SAVE DATA
# ==========================================
def save_photos():
    with open(DATA_FILE, "w") as f:
        json.dump(photos, f)

# ==========================================
# DASHBOARD HTML
# ==========================================
HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Deteksi Knalpot</title>

<style>
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
}

body{
    background:#0f0f0f;
    color:white;
    font-family:'Segoe UI',sans-serif;
}

header{
    background:#1a1a1a;
    border-bottom:2px solid #ff4444;
    padding:18px 24px;
}

header h1{
    font-size:28px;
}

.container{
    max-width:1200px;
    margin:auto;
    padding:24px;
}

.section-title{
    color:#888;
    margin-bottom:14px;
    letter-spacing:1px;
    text-transform:uppercase;
    font-size:13px;
}

.latest-card{
    display:flex;
    background:#1a1a1a;
    border:1px solid #2a2a2a;
    border-radius:12px;
    overflow:hidden;
    margin-bottom:28px;
}

.latest-card img{
    width:340px;
    height:240px;
    object-fit:cover;
    background:#111;
}

.latest-info{
    padding:24px;
    flex:1;
}

.latest-info h2{
    color:#ff4444;
    margin-bottom:12px;
}

.db{
    font-size:30px;
    font-weight:700;
    color:#44ff44;
    margin-bottom:10px;
}

.time{
    color:#aaa;
    margin-bottom:12px;
}

.size{
    display:inline-block;
    background:#2a2a2a;
    color:#888;
    padding:4px 10px;
    border-radius:6px;
    font-size:12px;
}

.grid{
    display:grid;
    grid-template-columns:repeat(auto-fill,minmax(230px,1fr));
    gap:16px;
}

.card{
    background:#1a1a1a;
    border:1px solid #2a2a2a;
    border-radius:10px;
    overflow:hidden;
}

.card img{
    width:100%;
    height:160px;
    object-fit:cover;
}

.card-info{
    padding:12px;
}

.card-db{
    color:#44ff44;
    font-weight:700;
    margin-bottom:6px;
}

.card-time{
    color:#888;
    font-size:12px;
}

.empty{
    color:#666;
}
</style>
</head>

<body>

<header>
<h1>🚗 Dashboard Deteksi Knalpot</h1>
</header>

<div class="container">

<div id="latest"></div>

<h3 class="section-title">🗂 Riwayat Deteksi</h3>

<div id="history" class="grid">
<p class="empty">Belum ada riwayat.</p>
</div>

</div>

<script>

async function loadData(){

    const res = await fetch('/photos');
    const data = await res.json();

    const latestDiv = document.getElementById('latest');
    const historyDiv = document.getElementById('history');

    if(data.length === 0){

        latestDiv.innerHTML =
            '<p class="empty">Belum ada deteksi</p>';

        historyDiv.innerHTML =
            '<p class="empty">Belum ada riwayat.</p>';

        return;
    }

    const latest = data[0];

    latestDiv.innerHTML = `
        <h3 class="section-title">📸 Foto Terbaru</h3>

        <div class="latest-card">

            <img src="data:image/jpeg;base64,${latest.image}">

            <div class="latest-info">

                <h2>🚨 Knalpot Terdeteksi</h2>

                <div class="db">${latest.db} dB</div>

                <div class="time">🕐 ${latest.timestamp}</div>

                <div class="size">${latest.size} bytes</div>

            </div>

        </div>
    `;

    if(data.length <= 1){

        historyDiv.innerHTML =
            '<p class="empty">Belum ada riwayat sebelumnya.</p>';

        return;
    }

    historyDiv.innerHTML = data.slice(1).map(p => `

        <div class="card">

            <img src="data:image/jpeg;base64,${p.image}">

            <div class="card-info">

                <div class="card-db">🔊 ${p.db} dB</div>

                <div class="card-time">🕐 ${p.timestamp}</div>

            </div>

        </div>

    `).join('');
}

loadData();
setInterval(loadData, 3000);

</script>

</body>
</html>
"""

# ==========================================
# HOME
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML

# ==========================================
# GET PHOTOS
# ==========================================
@app.get("/photos")
async def get_photos():
    return JSONResponse(photos)

# ==========================================
# UPLOAD FOTO + DB
# ==========================================
@app.post("/upload")
async def upload(
    file: UploadFile = File(...),
    db: float = Form(...)
):

    image_bytes = await file.read()

    wib = pytz.timezone("Asia/Jakarta")

    timestamp = datetime.now(wib).strftime("%d/%m/%Y %H:%M:%S")

    item = {
        "image": base64.b64encode(image_bytes).decode(),
        "db": round(db, 1),
        "size": len(image_bytes),
        "timestamp": timestamp
    }

    # Simpan paling baru di depan
    photos.insert(0, item)

    # Batasi maksimal 50 riwayat
    if len(photos) > 50:
        photos.pop()

    save_photos()

    print(f"UPLOAD {db:.1f} dB | {len(image_bytes)} bytes")

    return {"status":"ok"}

# ==========================================
# MAIN
# ==========================================
if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )

