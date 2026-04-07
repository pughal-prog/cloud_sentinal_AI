import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from data.aws_collector import collect_and_save
from data.preprocessor import preprocess
from models.trainer import train_all
from engine.decision_engine import run_decision_engine
from engine.attack_path import run_attack_analysis
from data.aws_collector import fetch_iam_misconfigs


def run_pipeline(instance_id: str, approved: bool = False):
    print("=" * 60)
    print("STEP 1: Collecting AWS Metrics")
    print("=" * 60)
    collect_and_save(instance_id)

    print("\n" + "=" * 60)
    print("STEP 2: Preprocessing Data")
    print("=" * 60)
    preprocess()

    print("\n" + "=" * 60)
    print("STEP 3: Training Models")
    print("=" * 60)
    train_all()

    print("\n" + "=" * 60)
    print("STEP 4: Running Decision Engine")
    print("=" * 60)
    from data.aws_collector import fetch_aws_metrics
    metrics = fetch_aws_metrics(instance_id)
    decision = run_decision_engine(metrics, approved=approved)

    print("\n" + "=" * 60)
    print("STEP 5: Running Attack Path Analysis")
    print("=" * 60)
    misconfigs = fetch_iam_misconfigs()
    attack_paths = run_attack_analysis(misconfigs)

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE — FINAL SUMMARY")
    print("=" * 60)
    print(f"Instance       : {instance_id}")
    print(f"Risk Level     : {decision['prediction']['risk_level']}")
    print(f"Failure Prob   : {decision['prediction']['failure_probability']}%")
    print(f"Action Taken   : {decision['action']}")
    print(f"Attack Paths   : {len(attack_paths)} path(s) detected")
    print("=" * 60)


if __name__ == "__main__":
    instance_id = os.getenv("EC2_INSTANCE_ID", "i-0123456789abcdef0")
    run_pipeline(instance_id, approved=False)
