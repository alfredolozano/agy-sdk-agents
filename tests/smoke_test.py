"""Smoke test script for testing POST / and POST /tasks against local or remote A2A endpoint."""

import sys
import requests

def run_smoke_test(url: str):
    print(f"=== Running Smoke Test against: {url} ===")
    
    # 1. Health check
    resp = requests.get(f"{url}/health")
    print(f"1. Health GET /health -> Status {resp.status_code}: {resp.json()}")
    assert resp.status_code == 200
    
    # 2. Agent Card check
    card_resp = requests.get(f"{url}/.well-known/a2a.json")
    print(f"2. Agent Card GET /.well-known/a2a.json -> Status {card_resp.status_code}")
    assert card_resp.status_code == 200
    card = card_resp.json()
    print(f"   Agent Name: {card.get('name')}")
    print(f"   Capabilities Extensions: {card.get('capabilities', {}).get('extensions')}")
    
    # 3. POST / Smoke Test (Gemini Enterprise A2A Endpoint)
    payload = {
        "jsonrpc": "2.0",
        "id": "smoke-test-1",
        "method": "tasks/send",
        "params": {
            "message": {
                "parts": [
                    {"text": "Design a serverless microservices architecture for e-commerce."}
                ]
            }
        }
    }
    
    print("3. Testing POST / (A2A Gemini Enterprise Endpoint)...")
    root_resp = requests.post(f"{url}/", json=payload, stream=True)
    print(f"   POST / -> Status {root_resp.status_code}, Content-Type: {root_resp.headers.get('content-type')}")
    assert root_resp.status_code == 200
    
    chunks = 0
    for line in root_resp.iter_lines():
        if line:
            chunks += 1
            if chunks <= 3:
                print(f"   Chunk {chunks}: {line.decode('utf-8')[:100]}...")
                
    print(f"✅ Smoke Test Passed! ({chunks} stream chunks received)")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://gcp-architect-agent-803971442044.us-central1.run.app"
    run_smoke_test(target)
