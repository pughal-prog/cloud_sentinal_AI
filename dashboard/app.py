from flask import Flask, request, jsonify
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from engine.decision_engine import run_decision_engine
from engine.attack_path import run_attack_analysis
from data.aws_collector import fetch_aws_metrics
from data.preprocessor import preprocess

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running"})


@app.route("/predict", methods=["POST"])
def predict_risk():
    data = request.get_json()
    metrics = data.get("metrics", {})

    if not metrics:
        return jsonify({"error": "No metrics provided"}), 400

    approved = data.get("approved", False)
    result = run_decision_engine(metrics, approved=approved)
    return jsonify(result)


@app.route("/collect/<instance_id>", methods=["GET"])
def collect_metrics(instance_id):
    metrics = fetch_aws_metrics(instance_id)
    return jsonify(metrics)


@app.route("/attack-paths", methods=["POST"])
def attack_paths():
    data = request.get_json()
    misconfigs = data.get("misconfigs", [])

    if not misconfigs:
        return jsonify({"error": "No misconfigs provided"}), 400

    paths = run_attack_analysis(misconfigs)
    return jsonify({"attack_paths": paths})


@app.route("/full-analysis/<instance_id>", methods=["GET"])
def full_analysis(instance_id):
    metrics = fetch_aws_metrics(instance_id)
    decision_result = run_decision_engine(metrics)

    return jsonify({
        "instance_id": instance_id,
        "metrics": metrics,
        "decision": decision_result,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
