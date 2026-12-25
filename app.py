"""Web interface for the validator. Run: python app.py"""
import json
from pathlib import Path

from flask import Flask, jsonify, request, send_file

from validator import validate

BASE = Path(__file__).parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.get("/")
def index():
    return send_file(BASE / "static" / "index.html")


@app.get("/sample")
def sample():
    return send_file(BASE / "sample_data" / "plots.geojson")


@app.post("/validate")
def check():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("features"), list):
        return jsonify(error="Please choose a GeoJSON FeatureCollection file."), 400
    required = tuple(f.strip() for f in request.args.get("require", "").split(",") if f.strip())
    try:
        issues = validate(data, required=required)
    except (AttributeError, TypeError, ValueError):
        return jsonify(error="This file is not valid GeoJSON."), 400
    return jsonify(features=len(data["features"]), issues=issues)


if __name__ == "__main__":
    app.run(port=8000)
