#!/usr/bin/env python3
"""Interactive Local CLI Test Runner for GCP Architect Agent."""

import sys
import json
import requests

def test_local_agent(prompt: str, url: str = "http://127.0.0.1:8000"):
    print(f"\n========================================================")
    print(f"🤖 Sending Prompt to Local Agent ({url}):")
    print(f"   '{prompt}'")
    print(f"========================================================\n")

    payload = {
        "id": "cli-test-001",
        "jsonrpc": "2.0",
        "method": "message/stream",
        "params": {
            "configuration": {"blocking": True},
            "message": {
                "kind": "message",
                "messageId": "msg-local-1",
                "role": "user",
                "parts": [{"kind": "text", "text": prompt}]
            }
        }
    }

    try:
        resp = requests.post(f"{url}/", json=payload, stream=True, timeout=30)
        if resp.status_code != 200:
            print(f"❌ Server Error: {resp.status_code}")
            print(resp.text)
            return

        print("📡 Streamed Response Events:\n")
        chunk_idx = 0
        for line in resp.iter_lines():
            if line:
                line_str = line.decode("utf-8").strip()
                if line_str.startswith("data: "):
                    line_str = line_str[6:]
                elif line_str.startswith("data:"):
                    line_str = line_str[5:]
                else:
                    continue

                chunk_idx += 1
                data = json.loads(line_str)
                result = data.get("result", {})

                kind = result.get("kind")

                if kind == "status-update":
                    su = result.get("statusUpdate", {})
                    state = su.get("status", {}).get("state")
                    final = su.get("final")
                    print(f"⏱️  [Status Update #{chunk_idx}] Task State: '{state}' (Final: {final})")

                elif kind == "message":
                    msg = result.get("message", {})
                    for part in msg.get("parts", []):
                        pkind = part.get("kind")
                        if pkind == "text":
                            txt = part.get("text", "")
                            print(f"\n💬 [Agent Message #{chunk_idx}]:\n{txt}")
                        elif pkind == "data":
                            d = part.get("data", {})
                            print(f"\n🎨 [A2UI Component #{chunk_idx}]:\n{json.dumps(d, indent=2)}")

        print(f"\n✅ Completed local interaction ({chunk_idx} total chunks received).\n")

    except Exception as e:
        print(f"❌ Exception connecting to local agent: {e}")

if __name__ == "__main__":
    user_prompt = sys.argv[1] if len(sys.argv) > 1 else "Design a multi-region HA database on Cloud Spanner and GKE."
    test_local_agent(user_prompt)
