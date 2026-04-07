import pickle
import numpy as np
import pandas as pd

MODEL_PATH = "models/failure_model.pkl"
RISK_MODEL_PATH = "models/risk_model.pkl"
ENCODER_PATH = "models/risk_encoder.pkl"

FEATURES = [
    "cpu_usage",
    "memory_usage",
    "latency_ms",
    "error_rate",
    "network_in",
    "disk_usage",
    "cpu_memory_ratio",
    "error_latency_score",
    "resource_pressure",
]


def load_models():
    with open(MODEL_PATH, "rb") as f:
        failure_model = pickle.load(f)
    with open(RISK_MODEL_PATH, "rb") as f:
        risk_model = pickle.load(f)
    with open(ENCODER_PATH, "rb") as f:
        encoder = pickle.load(f)
    return failure_model, risk_model, encoder


def prepare_input(metrics: dict):
    metrics["cpu_memory_ratio"] = metrics["cpu_usage"] / (metrics["memory_usage"] + 1)
    metrics["error_latency_score"] = metrics["error_rate"] * metrics["latency_ms"]
    metrics["resource_pressure"] = (
        metrics["cpu_usage"] + metrics["memory_usage"] + metrics["disk_usage"]
    ) / 3
    return pd.DataFrame([metrics])[FEATURES]


def predict(metrics: dict):
    failure_model, risk_model, encoder = load_models()
    input_df = prepare_input(metrics)

    failure_prob = failure_model.predict_proba(input_df)[0][1]
    failure_pred = int(failure_prob >= 0.5)

    risk_encoded = risk_model.predict(input_df)[0]
    risk_level = encoder.inverse_transform([risk_encoded])[0]

    confidence = round(max(failure_model.predict_proba(input_df)[0]) * 100, 2)

    return {
        "failure_predicted": bool(failure_pred),
        "failure_probability": round(failure_prob * 100, 2),
        "risk_level": risk_level,
        "confidence_score": confidence,
    }


if __name__ == "__main__":
    sample = {
        "cpu_usage": 88.0,
        "memory_usage": 76.0,
        "latency_ms": 1800.0,
        "error_rate": 45.0,
        "network_in": 5000.0,
        "disk_usage": 60.0,
    }
    result = predict(sample)
    print("[PREDICTOR] Result:", result)
