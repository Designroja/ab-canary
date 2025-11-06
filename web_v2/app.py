from flask import Flask, request, send_file, render_template_string, redirect, url_for
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import socket, time, threading

app = Flask(__name__)

UPLOAD_BUFFER = {"data": None}
UPLOAD_LOCK = threading.Lock()

TEMPLATE = """
<html><body style="font-family:Arial;">
<h2>Image Transform Service — v2 (Stylize + Watermark)</h2>
<p><strong>Container:</strong> {{ container }}</p>
<p><strong>Time:</strong> {{ ts }}</p>
<form method="POST" enctype="multipart/form-data">
  <input type="file" name="img" accept="image/*"><button>Upload & Stylize</button>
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
        img = Image.new("RGB", (900,480), (230,240,240))
        draw = ImageDraw.Draw(img)
        draw.text((30,30),"Sample Image - v2 (Stylized)", fill=(50,50,50))
        return img
    with UPLOAD_LOCK:
        data = UPLOAD_BUFFER.get("data")
    if data:
        try:
            return Image.open(BytesIO(data)).convert("RGB")
        except:
            pass
    img = Image.new("RGB",(900,480),(240,230,250))
    draw = ImageDraw.Draw(img)
    draw.text((30,30),"Fallback Sample v2",(10,10,40))
    return img

@app.route("/image.png")
def image():
    img = get_uploaded_or_sample()
    img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)
    img = ImageOps.posterize(img, 3)
    draw = ImageDraw.Draw(img)
    ts = time.strftime("%H:%M:%S")
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    except:
        font = ImageFont.load_default()
    draw.text((10, img.height-30), f"v2 {cid()} | {ts}", fill=(255,255,255), font=font)
    draw.text((img.width-180, img.height-60), "CANARY", font=font, fill=(255,80,80))
    buf = BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    resp = send_file(buf, mimetype="image/png")
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
