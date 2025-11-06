from flask import Flask, request, send_file, render_template_string, redirect, url_for
from io import BytesIO
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
import socket, time, threading

app = Flask(__name__)

UPLOAD_BUFFER = {"data": None}
UPLOAD_LOCK = threading.Lock()

TEMPLATE = """
<html><body style="font-family:Arial;">
<h2>Image Filter Service — v1 (Blur + Frame)</h2>
<p><strong>Container:</strong> {{ container }}</p>
<p><strong>Time:</strong> {{ ts }}</p>
<form method="POST" enctype="multipart/form-data">
  <input type="file" name="img" accept="image/*">
  <button>Upload & Filter</button>
</form>
<p>Or use sample image: <a href="/sample">sample</a></p>
<img src="/image.png?ts={{ ts }}" style="max-width:800px;border:1px solid #ccc;">
</body></html>
"""

def cid(): return socket.gethostname()[:12]

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST" and 'img' in request.files:
        data = request.files['img'].read()
        with UPLOAD_LOCK:
            UPLOAD_BUFFER["data"] = data
        return redirect(url_for("index", ts=int(time.time())))
    ts = request.args.get("ts") or int(time.time())
    return render_template_string(TEMPLATE, container=cid(), ts=ts)

@app.route("/sample")
def sample():
    return redirect(url_for("index", sample="1", ts=int(time.time())))

def get_uploaded_or_sample():
    if request.args.get("sample"):
        img = Image.new("RGB", (900,480), (250,250,230))
        draw = ImageDraw.Draw(img)
        draw.text((30,30), "Sample Image - v1", fill=(50,50,50))
        return img
    with UPLOAD_LOCK:
        data = UPLOAD_BUFFER.get("data")
    if data:
        try:
            return Image.open(BytesIO(data)).convert("RGB")
        except:
            pass
    img = Image.new("RGB",(900,480),(240,240,255))
    draw = ImageDraw.Draw(img)
    draw.text((30,30),"Fallback Sample v1",(10,10,40))
    return img

@app.route("/image.png")
def image():
    img = get_uploaded_or_sample()
    img = img.filter(ImageFilter.BLUR)
    img = ImageOps.expand(img, border=15, fill='blue')
    draw = ImageDraw.Draw(img)
    draw.text((10, img.height-30), f"v1 {cid()} | {time.strftime('%H:%M:%S')}", fill=(255,255,255))
    buf = BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    resp = send_file(buf, mimetype="image/png")
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
