# Principal GCP Solutions Architect Agent (`ge-agy-sdk-agents`)

An enterprise-grade **GCP Solutions Architect AI Agent** (`@GCPArchitect`) built using the **Google Antigravity (AGY) SDK**, **A2A (Agent-to-Agent)** protocol, **A2UI (Agent-to-UI)** framework, and **Developer Knowledge base**.

Hosted on **Google Cloud Run** and registered with **Gemini Enterprise App** (`ge-test-instance_1763486892988`).

---

## 🌟 Key Capabilities

1. **Grounded GCP Architecture Recommendations**
   - Answers complex production queries grounded in official GCP Architecture Framework guidelines, SLAs, quotas, and security boundaries.

2. **Interactive Mermaid Architecture Diagrams**
   - Renders visual architecture diagrams for Multi-Region RAG pipelines, Cloud Spanner topologies, Serverless Cloud Run microservices, and GKE clusters.

3. **Enterprise Scoping & Design Generation**
   - Generates structured Markdown artifacts: `SCOPE.md` (business scope & principles) and `SPEC.md` (technical design specifications).

4. **Production Terraform IaC Generation**
   - Outputs ready-to-apply HCL Terraform code (`.tf`) for requested GCP infrastructure.

5. **Rich Interactive UI (A2UI)**
   - Returns A2UI v0.8 cards with interactive buttons (`View Technical Spec`, `Deploy Terraform`, `Security Audit`) rendered natively inside Gemini Enterprise chat.

---

## 🏗️ Repository Architecture

```
ge-agy-sdk-agents/
├── gcp_architect_agent/
│   ├── __init__.py
│   ├── agent.py               # Principal GCP Architect Agent (AGY SDK logic)
│   ├── executor.py            # A2A Protocol Executor & Stream Handler
│   └── tools.py               # Knowledge search, Mermaid, A2UI, and Terraform tools
├── server/
│   ├── __init__.py
│   └── main.py                # FastAPI server (GET /.well-known/a2a.json, POST /, POST /tasks)
├── scripts/
│   └── deploy_and_register.py # Automated Cloud Run deploy & Discovery Engine registration
├── tests/
│   ├── test_server.py         # Local FastAPI unit test suite
│   └── smoke_test.py          # End-to-end A2A streaming smoke test
├── Dockerfile                 # Cloud Run deployment container definition
├── Procfile                   # Process configuration for web runner
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quickstart & Local Development

### 1. Installation

```bash
# Create virtual environment & install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Local Server

```bash
PYTHONPATH=. uvicorn server.main:app --host 0.0.0.0 --port 8080
```

### 3. Run Unit & Smoke Tests

```bash
# Unit Tests
PYTHONPATH=. python tests/test_server.py

# Live End-to-End Smoke Test
python tests/smoke_test.py http://localhost:8080
```

---

## ☁️ Deployment & Registration

To deploy to Cloud Run in project `agentspace-sandbox-465220` and register with Gemini Enterprise:

```bash
# Automated deployment and Discovery Engine registration
chmod +x scripts/deploy_and_register.py
./scripts/deploy_and_register.py
```

### Deployed Endpoints
- **Cloud Run Service**: `https://gcp-architect-agent-fdw6qweeqq-uc.a.run.app`
- **A2A Agent Card Discovery**: `https://gcp-architect-agent-fdw6qweeqq-uc.a.run.app/.well-known/a2a.json`
- **A2A Execution Stream**: `POST https://gcp-architect-agent-fdw6qweeqq-uc.a.run.app/`

---

## 📜 Agent Card Manifest (`/.well-known/a2a.json`)

```json
{
  "protocolVersion": "0.3",
  "name": "Principal GCP Solutions Architect",
  "description": "Expert GCP Architect agent powered by AGY SDK & Developer Knowledge MCP. Answers production GCP queries, generates Mermaid architecture diagrams, SCOPE/SPEC docs, and Terraform code.",
  "url": "https://gcp-architect-agent-fdw6qweeqq-uc.a.run.app",
  "iconUrl": "https://upload.wikimedia.org/wikipedia/commons/5/51/Google_Cloud_logo.svg",
  "version": "1.0.0",
  "defaultInputModes": ["text", "text/plain"],
  "defaultOutputModes": ["text", "text/plain"],
  "preferredTransport": "JSONRPC",
  "capabilities": {
    "streaming": true,
    "a2ui": true,
    "artifacts": true,
    "extensions": [
      {
        "uri": "https://a2ui.org/a2a-extension/a2ui/v0.8",
        "description": "Provides agent driven UI using the A2UI JSON format.",
        "params": {
          "acceptsInlineCatalogs": true
        }
      }
    ]
  },
  "skills": [
    {
      "id": "gcp-architecture-design",
      "name": "GCP Architecture Design",
      "description": "Generates multi-region, serverless, and enterprise RAG reference architectures with Mermaid diagrams.",
      "tags": ["gcp", "architecture", "design"]
    },
    {
      "id": "developer-knowledge-mcp",
      "name": "Developer Knowledge Base",
      "description": "Grounded search in official GCP Architecture Framework, limits, SLAs, and security best practices.",
      "tags": ["mcp", "docs", "knowledge"]
    },
    {
      "id": "terraform-iac-generation",
      "name": "Terraform IaC Generation",
      "description": "Generates production-grade Terraform HCL stacks for Cloud Run, GKE, Cloud Spanner, and Vertex AI.",
      "tags": ["terraform", "iac", "gcp"]
    }
  ]
}
```
