
import os
import base64
import uvicorn
import pytz

from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

# =========================
# Penyimpanan sementara
# =========================
photos = []

# =========================
# Dashboard HTML
# =========================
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
    color:#fff;
    font-family:'Segoe UI',sans-serif;
    min-height:100vh;
}

header{
    background:#1a1a1a;
    border-bottom:2px solid #ff4444;
    padding:16px 24px;
    display:flex;
    align-items:center;
    gap:12px;
}

header h1{
    font-size:20px;
    font-weight:700;
}

.dot{
    width:12px;
    height:12px;
    border-radius:50%;
    background:#444;
}

.dot.active{
    background:#44ff44;
}

.status-bar{
    background:#1a1a1a;
    padding:10px 24px;
    display:flex;
    align-items:center;
    gap:16px;
    font-size:13px;
    color:#888;
    border-bottom:1px solid #2a2a2a;
}

.badge{
    background:#2a2a2a;
    border-radius:20px;
    padding:4px 12px;
    font-size:12px;
}

.badge.online{
    background:#1a3a1a;
    color:#44ff44;
}

#count-badge{
    background:#ff4444;
    color:#fff;
    border-radius:20px;
    padding:4px 12px;
    font-size:12px;
    font-weight:700;
}

main{
    padding:24px;
    max-width:1200px;
    margin:0 auto;
}

.section-title{
    font-size:13px;
    color:#666;
    text-transform:uppercase;
    letter-spacing:2px;
    margin-bottom:16px;
}

#latest-card{
    background:#1a1a1a;
    border:1px solid #2a2a2a;
    border-radius:12px;
    overflow:hidden;
    display:flex;
    align-items:center;
    min-height:220px;
}

#latest-img-wrap{
    width:340px;
    min-width:340px;
    height:250px;
    background:#111;
    display:flex;
    align-items:center;
    justify-content:center;
}

#latest-img{
    max-width:100%;
    max-height:100%;
    display:none;
}

.no-photo{
    text-align:center;
    color:#444;
}

#latest-info{
    padding:24px;
    flex:1;
}

#latest-label{
    font-size:24px;
    font-weight:700;
    color:#ff4444;
    margin-bottom:10px;
}

#latest-db{
    font-size:34px;
    font-weight:700;
    color:#44ff44;
    margin-bottom:10px;
}

#latest-time{
    font-size:14px;
    color:#aaa;
    margin-bottom:16px;
}

#latest-size{
    font-size:12px;
    color:#666;
    background:#2a2a2a;
    padding:4px 10px;
    border-radius:6px;
    display:inline-block;
}

#grid{
    display:grid;
    grid-template-columns:repeat(auto-fill,minmax(220px,1fr));
    gap:16px;
    margin-top:20px;
}

.card{
    background:#1a1a1a;
    border:1px solid #2a2a2a;
    border-radius:10px;
    overflow:hidden;
}

.card img{
    width:100%;
    height:150px;
    object-fit:cover;
    display:block;
}

.card-info{
    padding:10px 12px;
}

.card-db{
    color:#44ff44;
    font-weight:700;
    margin-bottom:6px;
}

.card-time{
    font-size:12px;
    color:#888;
}

.empty-grid{
    color:#444;
    font-size:14px;
    padding:20px 0;
}
</style>
</head>

<body>

<header>
<div class="dot active"></div>
<h1>🚗 DETEKSI KNALPOT BISING</h1>
</header>

<div class="status-bar">
<span class="badge online">● Server Terhubung</span>
<span id="count-badge">0 Deteksi</span>
<span id="last-update" style="margin-left:auto">Menunggu data...</span>
</div>

<main>

<section style="margin-bottom:32px;">
<p class="section-title">📸 Foto Terbaru</p>

<div id="latest-card">

<div id="latest-img-wrap">

<div class="no-photo" id="placeholder">
<div style="font-size:48px;margin-bottom:8px;">📷</div>
<p>Belum ada foto</p>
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
<div id="grid">
<p class="empty-grid">Belum ada riwayat.</p>
</div>
</section>

</main>

<script>

let lastCount = 0;

async function loadData(){

    try{

        const res = await fetch('/photos');
        const data = await res.json();

        document.getElementById('count-badge').innerText =
            data.length + ' Deteksi';

        if(data.length > 0){

            const latest = data[0];

            document.getElementById('placeholder').style.display = 'none';

            const img = document.getElementById('latest-img');

            img.src =
                'data:image/jpeg;base64,' + latest.image;

            img.style.display = 'block';

            document.getElementById('latest-label').innerText =
                '🚨 Knalpot Terdeteksi';

            document.getElementById('latest-db').innerText =
                latest.db + ' dB';

            document.getElementById('latest-time').innerText =
                '🕐 ' + latest.timestamp;

            document.getElementById('latest-size').innerText =
                latest.size + ' bytes';

            document.getElementById('last-update').innerText =
                'Update: ' + latest.timestamp;

            const grid = document.getElementById('grid');

            if(data.length > 1){

                grid.innerHTML = data.slice(1).map(p => `

                    <div class="card">

                        <img src="data:image/jpeg;base64,${p.image}">

                        <div class="card-info">

                            <div class="card-db">🔊 ${p.db} dB</div>

                            <div class="card-time">🕐 ${p.timestamp}</div>

                        </div>

                    </div>

                `).join('');

            }else{

                grid.innerHTML =
                    '<p class="empty-grid">Belum ada riwayat sebelumnya.</p>';
            }
        }

    }catch(e){

        console.log(e);
    }

    setTimeout(loadData,2000);
}

loadData();

</script>

</body>
</html>
"""

# =========================
# Dashboard
# =========================
@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML

# =========================
# API data foto
# =========================
@app.get("/photos")
async def get_photos():
    return JSONResponse(photos)

# =========================
# Upload dari ESP32
# =========================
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

# =========================
# Menjalankan server
# =========================
if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080)),
        log_level="info"
    )
```
