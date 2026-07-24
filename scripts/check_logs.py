#!/usr/bin/env python3
import subprocess
import json

def fetch_logs(filter_str, limit=20):
    cmd = [
        "gcloud", "logging", "read",
        filter_str,
        "--project=agentspace-sandbox-465220",
        f"--limit={limit}",
        "--format=json"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error fetching logs for filter [{filter_str}]:", res.stderr)
        return []
    try:
        return json.loads(res.stdout)
    except Exception as e:
        print("Failed to parse JSON output:", e)
        return []

print("=== 1. Checking Cloud Run Logs ===")
run_logs = fetch_logs('resource.type="cloud_run_revision" AND resource.labels.service_name="gcp-architect-agent"')
print(f"Found {len(run_logs)} Cloud Run logs.")
for log in run_logs[:10]:
    ts = log.get("timestamp")
    payload = log.get("textPayload") or log.get("jsonPayload")
    proto = log.get("httpRequest", {}).get("requestUrl") if log.get("httpRequest") else ""
    status = log.get("httpRequest", {}).get("status") if log.get("httpRequest") else ""
    print(f"[{ts}] {status} {proto} -> {payload}")

print("\n=== 2. Checking Discovery Engine / Assistant / Agent Logs ===")
de_logs = fetch_logs('resource.type="audited_resource" OR logName:"discoveryengine" OR logName:"cloudaudit" OR "10823173111736724333"')
print(f"Found {len(de_logs)} Discovery Engine audit/activity logs.")
for log in de_logs[:10]:
    ts = log.get("timestamp")
    log_name = log.get("logName")
    payload = log.get("jsonPayload") or log.get("protoPayload") or log.get("textPayload")
    print(f"[{ts}] [{log_name}] -> {json.dumps(payload, indent=2)[:300]}")

print("\n=== 3. Checking All Recent Error/Warning Logs in Project ===")
err_logs = fetch_logs('severity>=WARNING')
print(f"Found {len(err_logs)} WARNING/ERROR severity logs in project.")
for log in err_logs[:10]:
    ts = log.get("timestamp")
    sev = log.get("severity")
    res_type = log.get("resource", {}).get("type")
    payload = log.get("textPayload") or log.get("jsonPayload") or log.get("protoPayload")
    print(f"[{ts}] [{sev}] [{res_type}] -> {json.dumps(payload, indent=2)[:300] if isinstance(payload, dict) else str(payload)[:300]}")
