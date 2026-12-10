"""pip install flask requests beautifulsoup4 ；python app.py ；開啟 http://127.0.0.1:5000"""
import json, os, subprocess, sys, threading
from pathlib import Path
from flask import Flask, jsonify, request

BASE = Path(__file__).parent
app = Flask(__name__)
lock = threading.Lock()


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/data")
def data():
    f = BASE / "institutes.json"
    return jsonify(json.loads(f.read_text(encoding="utf-8")) if f.exists() else [])


@app.post("/api/scrape")
def scrape():
    if request.headers.get("X-Requested-With") != "tsn":
        return jsonify(error="不允許的請求"), 403
    if not lock.acquire(blocking=False):
        return jsonify(error="爬蟲正在執行中"), 409
    try:
        p = subprocess.run([sys.executable, "tsn_scraper.py"], cwd=BASE, timeout=900,
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if p.returncode:
            return jsonify(error=(p.stderr or p.stdout)[-800:]), 500
        return data()
    except subprocess.TimeoutExpired:
        return jsonify(error="執行超過 15 分鐘，已停止"), 500
    finally:
        lock.release()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)