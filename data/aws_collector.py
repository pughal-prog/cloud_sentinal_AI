import boto3
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")


def get_cloudwatch_client():
    return boto3.client(
        "cloudwatch",
        region_name=AWS_REGION,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    )


def get_config_client():
    return boto3.client(
        "config",
        region_name=AWS_REGION,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    )


def fetch_metric(cw_client, namespace, metric_name, instance_id, hours=1):
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=hours)

    response = cw_client.get_metric_statistics(
        Namespace=namespace,
        MetricName=metric_name,
        Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
        StartTime=start_time,
        EndTime=end_time,
        Period=300,
        Statistics=["Average"],
    )

    datapoints = response.get("Datapoints", [])
    if not datapoints:
        return 0.0
    latest = sorted(datapoints, key=lambda x: x["Timestamp"])[-1]
    return round(latest["Average"], 2)


def fetch_aws_metrics(instance_id):
    cw = get_cloudwatch_client()

    cpu = fetch_metric(cw, "AWS/EC2", "CPUUtilization", instance_id)
    memory = fetch_metric(cw, "CWAgent", "mem_used_percent", instance_id)
    latency = fetch_metric(cw, "AWS/ApplicationELB", "TargetResponseTime", instance_id)
    error_rate = fetch_metric(cw, "AWS/ApplicationELB", "HTTPCode_Target_5XX_Count", instance_id)
    network_in = fetch_metric(cw, "AWS/EC2", "NetworkIn", instance_id)
    disk_usage = fetch_metric(cw, "CWAgent", "disk_used_percent", instance_id)

    return {
        "instance_id": instance_id,
        "timestamp": datetime.utcnow().isoformat(),
        "cpu_usage": cpu,
        "memory_usage": memory,
        "latency_ms": latency * 1000 if latency else 0.0,
        "error_rate": error_rate,
        "network_in": network_in,
        "disk_usage": disk_usage,
    }


def fetch_iam_misconfigs():
    config_client = get_config_client()
    results = []

    response = config_client.describe_compliance_by_resource(
        ComplianceTypes=["NON_COMPLIANT"]
    )

    for item in response.get("ComplianceByResources", []):
        results.append({
            "resource_type": item.get("ResourceType"),
            "resource_id": item.get("ResourceId"),
            "compliance": item.get("Compliance", {}).get("ComplianceType"),
        })

    return results


def collect_and_save(instance_id, output_path="data/aws_metrics.csv"):
    metrics = fetch_aws_metrics(instance_id)
    df = pd.DataFrame([metrics])

    if os.path.exists(output_path):
        existing = pd.read_csv(output_path)
        df = pd.concat([existing, df], ignore_index=True)

    df.to_csv(output_path, index=False)
    print(f"[DATA COLLECTOR] Metrics saved for instance: {instance_id}")
    return df


if __name__ == "__main__":
    instance_id = os.getenv("EC2_INSTANCE_ID", "i-0123456789abcdef0")
    collect_and_save(instance_id)
