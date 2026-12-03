import json
import math
import re
from pathlib import Path
from flask import Flask, request, jsonify
from database import get_connection
from engine.grid_engine import BOROUGH_BOUNDS, get_grid_cell

app = Flask(__name__, static_folder=str(Path(__file__).with_name("ui")), static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
CATEGORIES = {"Pothole", "Water Leak", "Streetlight", "Sidewalk", "Damaged Sign"}

@app.get("/")
def index():
    return app.send_static_file("index.html")

@app.post("/get-grid")
def get_grid():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON object required"), 400
    borough = data.get("borough", "Manhattan")
    lat, lon = data.get("latitude"), data.get("longitude")
    if not isinstance(borough, str) or borough not in BOROUGH_BOUNDS:
        return jsonify(error="Unknown borough"), 400
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (lat, lon)):
        return jsonify(error="Numeric coordinates required"), 400
    b = BOROUGH_BOUNDS[borough]
    if not (b["lat_min"] <= lat <= b["lat_max"] and b["lon_min"] <= lon <= b["lon_max"]):
        return jsonify(error="Coordinates outside borough bounding box"), 400
    return jsonify(grid=get_grid_cell(borough, lat, lon))

def valid_record(r):
    return (isinstance(r, dict) and isinstance(r.get("id"), str)
            and 0 < len(r["id"]) <= 100
            and isinstance(r.get("cellId"), str)
            and re.fullmatch(r"Cell-[1-9][0-9]{0,5}", r["cellId"])
            and isinstance(r.get("category"), str) and r["category"] in CATEGORIES
            and all(type(r.get(k)) in (str, int) and str(r[k]) in {"1","2","3","4","5"} for k in ("size","quantity"))
            and isinstance(r.get("description"), str) and len(r["description"]) <= 2000
            and isinstance(r.get("submittedAt"), str) and len(r["submittedAt"]) <= 40
            and type(r.get("isDemo")) is bool)

@app.route("/api/dashboard", methods=["GET", "PUT"])
def dashboard():
    if request.method == "PUT":
        records = request.get_json(silent=True)
        if not isinstance(records, list) or len(records) > 10000 or not all(valid_record(r) for r in records):
            return jsonify(error="Invalid dashboard records"), 400
        if len({r["id"] for r in records}) != len(records):
            return jsonify(error="Duplicate complaint IDs"), 400
        fields = ("id","cellId","category","size","quantity","description","submittedAt","isDemo")
        records = [{k:r[k] for k in fields} for r in records]
    from contextlib import closing
    with closing(get_connection()) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS dashboard_snapshot (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)")
        if request.method == "PUT":
            conn.execute("INSERT INTO dashboard_snapshot VALUES (1, ?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload", (json.dumps(records),))
            return jsonify(count=len(records))
        row = conn.execute("SELECT payload FROM dashboard_snapshot WHERE id=1").fetchone()
        return jsonify(json.loads(row[0]) if row else [])

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
