from models.predictor import predict


ACTIONS = {
    "Low": "auto_fix",
    "Medium": "request_approval",
    "High": "alert_only",
}


def simulate_action(action, metrics):
    print(f"[SIMULATION] Simulating action: {action}")
    if action == "auto_fix":
        if metrics["cpu_usage"] > 85:
            print("[SIMULATION] Would restart overloaded service")
        if metrics["memory_usage"] > 85:
            print("[SIMULATION] Would clear memory cache")
        return True
    elif action == "request_approval":
        print("[SIMULATION] Would send approval request to DevOps team")
        return True
    elif action == "alert_only":
        print("[SIMULATION] Would send critical alert to security/ops team")
        return True
    return False


def execute_action(action, metrics, approved=False):
    if action == "auto_fix":
        print("[ENGINE] Auto-fixing low risk issue...")
        return {"status": "executed", "action": action, "rollback_available": True}

    elif action == "request_approval":
        if approved:
            print("[ENGINE] Approval received. Executing medium risk fix...")
            return {"status": "executed", "action": action, "rollback_available": True}
        else:
            print("[ENGINE] Waiting for human approval...")
            return {"status": "pending_approval", "action": action}

    elif action == "alert_only":
        print("[ENGINE] High risk detected. Alert sent. No auto-action taken.")
        return {"status": "alerted", "action": action, "rollback_available": False}


def rollback(action_result):
    if action_result.get("rollback_available"):
        print("[ROLLBACK] Rolling back last action to stable state...")
        return {"status": "rolled_back"}
    print("[ROLLBACK] No rollback available for this action.")
    return {"status": "no_rollback"}


def run_decision_engine(metrics: dict, approved=False):
    prediction = predict(metrics)

    print("\n[DECISION ENGINE] Prediction Result:")
    print(f"  Failure Predicted : {prediction['failure_predicted']}")
    print(f"  Failure Probability: {prediction['failure_probability']}%")
    print(f"  Risk Level        : {prediction['risk_level']}")
    print(f"  Confidence Score  : {prediction['confidence_score']}%")

    risk = prediction["risk_level"]
    action = ACTIONS.get(risk, "alert_only")

    print(f"\n[DECISION ENGINE] Action Selected: {action}")

    simulate_action(action, metrics)
    result = execute_action(action, metrics, approved=approved)

    print(f"[DECISION ENGINE] Execution Result: {result}")

    return {
        "prediction": prediction,
        "action": action,
        "result": result,
    }


if __name__ == "__main__":
    sample_metrics = {
        "cpu_usage": 88.0,
        "memory_usage": 76.0,
        "latency_ms": 1800.0,
        "error_rate": 45.0,
        "network_in": 5000.0,
        "disk_usage": 60.0,
    }
    run_decision_engine(sample_metrics, approved=False)
