
import os
import base64
import uvicorn
import pytz

from datetime import datetime
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

# Menyimpan data sementara
photos = []

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Deteksi Knalpot</title>
<style>
body{
    background:#111;
    color:white;
    font-family:Arial, sans-serif;
    padding:20px;
}

.card{
    background:#222;
    border-radius:10px;
    padding:20px;
    margin-bottom:20px;
}

img{
    max-width:100%;
    border-radius:10px;
}

.db{
    color:#44ff44;
    font-size:28px;
    font-weight:bold;
}

.time{
    color:#aaa;
    font-size:14px;
}
</style>
</head>
<body>

<h1>🚗 Dashboard Deteksi Knalpot</h1>

<div id="content">
    <p>Belum ada deteksi</p>
</div>

<script>
async function loadData(){

    const res = await fetch('/photos');
    const data = await res.json();

    const content = document.getElementById('content');

    if(data.length === 0){
        content.innerHTML = '<p>Belum ada deteksi</p>';
        return;
    }

    const latest = data[0];

    content.innerHTML =
        '<div class="card">' +
        '<h2>📸 Foto Terbaru</h2>' +
        '<img src="data:image/jpeg;base64,' + latest.image + '">' +
        '<p class="db">🔊 ' + latest.db + ' dB</p>' +
        '<p class="time">🕐 ' + latest.timestamp + '</p>' +
        '</div>';
}

loadData();
setInterval(loadData, 2000);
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

    wib = pytz.timezone("Asia/Jakarta")

    timestamp = datetime.now(wib).strftime("%d/%m/%Y %H:%M:%S")

    photos.insert(0, {
        "image": base64.b64encode(image_bytes).decode(),
        "db": round(db, 1),
        "timestamp": timestamp
    })

    print(f"UPLOAD {db:.1f} dB")

    return {"status": "ok"}

if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8080))
    )

