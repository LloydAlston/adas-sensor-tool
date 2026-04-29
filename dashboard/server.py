import json
from pathlib import Path
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder=".")
CORS(app)

BASE = Path(__file__).parent.parent
RESULTS = BASE / "output" / "results.json"


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/results")
def results():
    if not RESULTS.exists():
        return jsonify({
            "error": "Run python run_pipeline.py first"
        }), 404
    return jsonify(json.loads(RESULTS.read_text()))


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "data_ready": RESULTS.exists()
    })


if __name__ == "__main__":
    print("\n  Dashboard running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
