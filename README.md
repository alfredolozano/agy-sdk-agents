# 🏛️ Principal GCP Solutions Architect Agent (`agy-sdk-agents`)

An open-source, enterprise-grade **GCP Solutions Architect AI Agent** (`@GCPArchitect`) built using the **Google Antigravity (AGY) SDK**, **Agent-to-Agent (A2A)** protocol, and **Agent-to-UI (A2UI)** rich interactive component specification.

This repository serves as a reference implementation for developers building autonomous, stateful, and skill-equipped AI agents compatible with **Gemini Enterprise Agent Platform** and custom A2A environments.

---

## 🌟 Key Features

1. **Google Antigravity (AGY) SDK Integration**:
   - Built using `google.antigravity.Agent` and `LocalAgentConfig` with `gemini-3.6-flash`.
   - Supports active skills loading (`skills_paths`) and tool capabilities (`BuiltinTools`).

2. **Grounded GCP Architectural Guidance**:
   - Provides deep, technical recommendations grounded in the **GCP Architecture Framework** (Reliability, Security, Performance, Cost, Operational Excellence).

3. **Monospaced ASCII & Unicode Topology Maps**:
   - Generates clean, UI-compatible text topology maps (` ```text `) illustrating load balancers, VPC boundaries, databases, and microservices.

4. **Production Terraform IaC Generation**:
   - Produces copy-paste ready HashiCorp Terraform (`.tf` / ` ```hcl `) stacks equipped with KMS CMEK encryption, Workload Identity, and Private Service Connect.

5. **Rich Interactive Component Support (A2UI v0.8)**:
   - Yields structured A2UI (`application/a2ui+json`) card payloads for interactive buttons and visual action widgets natively inside Gemini Enterprise chat.

---

## 🏗️ Repository Structure

```text
agy-sdk-agents/
├── gcp_architect_agent/
│   ├── __init__.py
│   ├── agent.py               # Principal GCP Architect Agent (AGY SDK logic)
│   ├── executor.py            # A2A Protocol Executor & SSE Stream Handler
│   └── tools.py               # Grounded knowledge search, ASCII maps, A2UI, & Terraform generators
├── skills/                    # Antigravity Skill Definitions
│   ├── gcp-architecture-designer/SKILL.md
│   ├── terraform-generator/SKILL.md
│   └── a2ui-builder/SKILL.md
├── server/
│   ├── __init__.py
│   └── main.py                # FastAPI A2A Protocol Server (GET /.well-known/a2a.json, POST /)
├── scripts/
│   ├── run_local_antigravity_agent.py # Local CLI runner for instant testing
│   └── deploy_and_register.py         # Cloud Run deployment & A2A registration helper
├── tests/
│   ├── test_server.py         # FastAPI endpoint unit test suite
│   └── smoke_test.py          # A2A streaming smoke test
├── Dockerfile                 # Container definition for Cloud Run / Docker deployment
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quickstart & Local Execution

### 1. Installation

Clone the repository and set up a virtual environment:

```bash
git clone git@github.com:alfredolozano/agy-sdk-agents.git
cd agy-sdk-agents

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Local Interactive Antigravity Agent

Run prompts locally in an autonomous Antigravity loop:

```bash
python3 scripts/run_local_antigravity_agent.py "Design an Enterprise RAG architecture on GCP with Vertex AI Search and Cloud Spanner."
```

### 3. Run FastAPI A2A Server Locally

```bash
PYTHONPATH=. uvicorn server.main:app --host 0.0.0.0 --port 8000
```

Verify agent card discovery at `http://localhost:8000/.well-known/a2a.json`.

---

## ☁️ Deploying to Google Cloud Run

To deploy your own instance to Google Cloud Run and register with your Gemini Enterprise Assistant:

```bash
export GCP_PROJECT="your-gcp-project-id"
export GCP_LOCATION="global"

python3 scripts/deploy_and_register.py
```

---

## 📜 Agent Manifest (`/.well-known/a2a.json`)

```json
{
  "protocolVersion": "0.3.0",
  "name": "Principal GCP Solutions Architect",
  "description": "Expert GCP Architect agent powered by AGY SDK & Developer Knowledge. Answers production GCP queries, generates ASCII architecture diagrams, SCOPE/SPEC docs, and Terraform code.",
  "url": "https://your-cloud-run-url.a.run.app",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "a2ui": true,
    "extensions": [
      {
        "uri": "https://a2ui.org/a2a-extension/a2ui/v0.8",
        "description": "Provides agent driven UI using the A2UI JSON format."
      }
    ]
  }
}
```

---

## 📄 License

Apache License 2.0. Open source reference implementation.
