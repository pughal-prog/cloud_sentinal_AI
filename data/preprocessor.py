import pandas as pd
import numpy as np
import os


def load_data(path="data/aws_metrics.csv"):
    df = pd.read_csv(path)
    return df


def clean_data(df):
    df.drop_duplicates(inplace=True)
    df.fillna(df.median(numeric_only=True), inplace=True)
    return df


def engineer_features(df):
    df["cpu_memory_ratio"] = df["cpu_usage"] / (df["memory_usage"] + 1)
    df["error_latency_score"] = df["error_rate"] * df["latency_ms"]
    df["resource_pressure"] = (df["cpu_usage"] + df["memory_usage"] + df["disk_usage"]) / 3

    df["failure_label"] = np.where(
        (df["cpu_usage"] > 85) |
        (df["memory_usage"] > 85) |
        (df["error_rate"] > 50) |
        (df["latency_ms"] > 2000),
        1, 0
    )

    df["risk_level"] = pd.cut(
        df["resource_pressure"],
        bins=[0, 40, 70, 100],
        labels=["Low", "Medium", "High"]
    )

    return df


def preprocess(path="data/aws_metrics.csv", save_path="data/processed_metrics.csv"):
    df = load_data(path)
    df = clean_data(df)
    df = engineer_features(df)
    df.to_csv(save_path, index=False)
    print(f"[PREPROCESSOR] Processed data saved to {save_path}")
    return df


if __name__ == "__main__":
    preprocess()
