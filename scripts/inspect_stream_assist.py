#!/usr/bin/env python3
import subprocess
import json

cmd = [
    "gcloud", "logging", "read",
    'logName:"discoveryengine.googleapis.com%2Fgemini_enterprise_user_activity"',
    "--project=agentspace-sandbox-465220",
    "--limit=5",
    "--format=json"
]
res = subprocess.run(cmd, capture_output=True, text=True)
logs = json.loads(res.stdout)

for idx, log in enumerate(logs):
    print(f"--- LOG ENTRY {idx+1} ---")
    print(json.dumps(log, indent=2))
