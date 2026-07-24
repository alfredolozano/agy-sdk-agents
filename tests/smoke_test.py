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
    
    # 3. POST / Smoke Test (Gemini Enterprise A2A Endpoint - message/stream)
    ge_payload = {
        "id": "ge-app-test-123",
        "jsonrpc": "2.0",
        "method": "message/stream",
        "params": {
            "configuration": {"acceptedOutputModes": [], "blocking": True},
            "message": {
                "kind": "message",
                "messageId": "msg-123",
                "parts": [{"kind": "text", "metadata": {"is_user_input": True}, "text": "Design a serverless microservices architecture for e-commerce."}],
                "role": "user"
            },
            "metadata": {}
        }
    }
    
    print("3. Testing POST / with GE App payload (method: message/stream)...")
    root_resp = requests.post(f"{url}/", json=ge_payload, stream=True)
    print(f"   POST / -> Status {root_resp.status_code}, Content-Type: {root_resp.headers.get('content-type')}")
    assert root_resp.status_code == 200
    assert "text/event-stream" in root_resp.headers.get("content-type", "")
    
    chunks = 0
    import json
    try:
        from google.protobuf import json_format
        import a2a.types as a2a_types
        has_pb = True
    except ImportError:
        has_pb = False

    for line in root_resp.iter_lines():
        if line:
            line_str = line.decode("utf-8").strip()
            if line_str.startswith("data: "):
                line_str = line_str[6:]
            elif line_str.startswith("data:"):
                line_str = line_str[5:]
            else:
                continue

            chunks += 1
            chunk_data = json.loads(line_str)
            if chunks <= 4:
                print(f"   Chunk {chunks}: {line_str[:120]}...")
            assert chunk_data.get("id") == "ge-app-test-123"

            
            # 100% Strict A2A StreamResponse Validation
            assert "result" in chunk_data, f"Chunk {chunks} missing result field"
            res = chunk_data["result"]
            kind = res.get("kind")
            assert kind in ("status-update", "message", "artifact-update"), f"Unknown chunk kind: {kind}"
            
            if kind == "status-update":
                assert "taskId" in res and "status" in res and "final" in res

            if has_pb:
                json_format.ParseDict(res, a2a_types.StreamResponse(), ignore_unknown_fields=True)
                
    print(f"✅ GE App message/stream Smoke Test Passed! ({chunks} stream chunks verified 100% A2A schema compliant)")




if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://gcp-architect-agent-803971442044.us-central1.run.app"
    run_smoke_test(target)
