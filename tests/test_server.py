"""Local test for GCP Architect Agent FastAPI endpoints."""

import sys
from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    print(f"Health response: {response.status_code}, {response.json()}")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    print("✅ Health check test passed!")

def test_agent_card():
    response = client.get("/.well-known/a2a.json")
    print(f"Agent Card response: {response.status_code}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Principal GCP Solutions Architect"
    assert data["protocolVersion"] == "0.3.0"
    assert len(data["skills"]) >= 3
    print("✅ Agent Card test passed!")

if __name__ == "__main__":
    test_health()
    test_agent_card()
    print("🎉 All local tests passed!")
