#!/usr/bin/env python3
import subprocess
import requests
import json

token = subprocess.run("gcloud auth print-access-token", shell=True, capture_output=True, text=True).stdout.strip()
url = "https://discoveryengine.googleapis.com/v1alpha/projects/803971442044/locations/global/collections/default_collection/engines/ge-test-instance_1763486892988/assistants/default_assistant/agents/10823173111736724333"
headers = {"Authorization": f"Bearer {token}", "x-goog-user-project": "agentspace-sandbox-465220"}
resp = requests.get(url, headers=headers)
print("HTTP Status:", resp.status_code)
print(json.dumps(resp.json(), indent=2))
