#!/usr/bin/env python3
import subprocess
import requests
import json

token = subprocess.run("gcloud auth print-access-token", shell=True, capture_output=True, text=True).stdout.strip()
url = "https://discoveryengine.googleapis.com/v1alpha/projects/803971442044/locations/global/collections/default_collection/engines/ge-test-instance_1763486892988/assistants/default_assistant:streamAssist"
headers = {
    "Authorization": f"Bearer {token}",
    "x-goog-user-project": "agentspace-sandbox-465220",
    "Content-Type": "application/json"
}
payload = {
    "query": {
        "parts": [
            {"text": "Design a serverless microservices architecture on GCP."}
        ]
    },
    "agentsSpec": {
        "agentSpecs": [
            {"agentId": "10823173111736724333"}
        ]
    }
}

print(f"Sending StreamAssist request to Discovery Engine for agent 10823173111736724333...")
resp = requests.post(url, headers=headers, json=payload, stream=True)
print(f"HTTP Status: {resp.status_code}")
print(f"Response Headers: {resp.headers}")

for line in resp.iter_lines():
    if line:
        print(line.decode("utf-8")[:300])
