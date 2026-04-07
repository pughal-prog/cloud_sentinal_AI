import pandas as pd
import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score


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

MODEL_PATH = "models/failure_model.pkl"
RISK_MODEL_PATH = "models/risk_model.pkl"
ENCODER_PATH = "models/risk_encoder.pkl"


def load_processed_data(path="data/processed_metrics.csv"):
    df = pd.read_csv(path)
    df.dropna(subset=FEATURES + ["failure_label", "risk_level"], inplace=True)
    return df


def train_failure_model(df):
    X = df[FEATURES]
    y = df["failure_label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("[FAILURE MODEL] Accuracy:", accuracy_score(y_test, y_pred))
    print(classification_report(y_test, y_pred))

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print(f"[FAILURE MODEL] Saved to {MODEL_PATH}")
    return model


def train_risk_model(df):
    le = LabelEncoder()
    df["risk_encoded"] = le.fit_transform(df["risk_level"])

    X = df[FEATURES]
    y = df["risk_encoded"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("[RISK MODEL] Accuracy:", accuracy_score(y_test, y_pred))
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    with open(RISK_MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    with open(ENCODER_PATH, "wb") as f:
        pickle.dump(le, f)

    print(f"[RISK MODEL] Saved to {RISK_MODEL_PATH}")
    return model, le


def train_all():
    df = load_processed_data()
    train_failure_model(df)
    train_risk_model(df)


if __name__ == "__main__":
    train_all()
