import os
import subprocess
import requests
import json

project_id = os.environ.get("GCP_PROJECT", "my-gcp-project")
engine_id = os.environ.get("GEMINI_ENTERPRISE_APP_ID", "my-ge-app-id")
agent_id = os.environ.get("AGENT_RESOURCE_ID", "my-agent-id")

token = subprocess.run("gcloud auth print-access-token", shell=True, capture_output=True, text=True).stdout.strip()
url = f"https://discoveryengine.googleapis.com/v1alpha/projects/{project_id}/locations/global/collections/default_collection/engines/{engine_id}/assistants/default_assistant:streamAssist"
headers = {
    "Authorization": f"Bearer {token}",
    "x-goog-user-project": project_id,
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
            {"agentId": agent_id}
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
