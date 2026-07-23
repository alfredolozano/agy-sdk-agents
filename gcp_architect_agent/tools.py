"""Tools for the Principal GCP Solutions Architect Agent."""

import json
from typing import Dict, Any, List, Optional


def search_developer_knowledge(query: str, category: Optional[str] = None) -> str:
    """Searches official Google Cloud Developer Knowledge base and architecture guides.
    
    Args:
        query: Search query for GCP architecture, service limits, or best practices.
        category: Optional category filter (e.g., 'security', 'compute', 'database', 'ai').
    """
    # Simulated integration with Developer Knowledge MCP / GCP Architecture Framework
    knowledge_database = {
        "multi-region spanner": (
            "Cloud Spanner Multi-Region configuration provides 99.999% availability SLA, "
            "synchronous replication across multi-region locations, and transparent failover. "
            "Best practice: Use read-write transaction boundaries wisely and avoid hotspotting primary keys."
        ),
        "vertex ai rag": (
            "Vertex AI Vector Search combined with Spanner or BigQuery provides enterprise RAG. "
            "Use hybrid search (dense embeddings + sparse lexical) with Gemini 3.5 Flash for sub-50ms latency. "
            "Set up Private Service Connect (PSC) for secure VPC endpoint communication."
        ),
        "gke autopilot security": (
            "GKE Autopilot enforces security best practices by default: Workload Identity, "
            "shielded nodes, binary authorization, and managed node pools. "
            "Pair with Artifact Registry and Vulnerability Scanning."
        ),
        "cloud run microservices": (
            "Cloud Run v2 supports gRPC, WebSocket, direct VPC egress, and HTTP/2. "
            "For zero-scale cost efficiency, set min-instances=0 and max-instances based on concurrency (default 80)."
        )
    }

    query_lower = query.lower()
    matches = []
    for key, content in knowledge_database.items():
        if key in query_lower or any(term in query_lower for term in key.split()):
            matches.append(f"### Guidance on {key.title()}\n{content}")

    if not matches:
        return (
            f"### GCP Architecture Guide Results for: '{query}'\n"
            "According to the GCP Architecture Framework:\n"
            "- Ensure defense-in-depth using Service Perimeter (VPC Service Controls) & IAM Workload Identity.\n"
            "- Implement Infrastructure as Code (Terraform) with state stored in GCS with object versioning.\n"
            "- Monitor application performance using Cloud Monitoring, Trace, and Structured Logging."
        )

    return "\n\n".join(matches)


def generate_architecture_diagram(system_name: str, topology_type: str) -> str:
    """Generates a Mermaid architecture diagram for GCP infrastructure topologies.
    
    Args:
        system_name: Name of the architecture or application.
        topology_type: Type of architecture ('rag_pipeline', 'serverless_microservice', 'multi_region_db', 'data_mesh').
    """
    diagrams = {
        "rag_pipeline": """```mermaid
graph TD
    User([Enterprise User / Gemini App]) -->|HTTPS / A2A| ALB[Global External HTTP S L7 Load Balancer]
    ALB -->|PSC| GKE[GKE Autopilot Microservices]
    GKE -->|Embeddings| Vector[Vertex AI Vector Search]
    GKE -->|Context Retrieval| Spanner[(Cloud Spanner Multi-Region)]
    GKE -->|Cache| Redis[(Memorystore for Redis Cluster)]
    GKE -->|LLM Inference| Gemini[Gemini 3.5 Flash / Vertex AI]
    
    style ALB fill:#4285F4,color:#fff
    style GKE fill:#34A853,color:#fff
    style Vector fill:#EA4335,color:#fff
    style Spanner fill:#FBBC05,color:#000
```""",
        "serverless_microservice": """```mermaid
graph LR
    Client([Client App]) -->|HTTPS| Run[Cloud Run Microservices]
    Run -->|VPC Connector| SQL[(Cloud SQL Postgres - HA)]
    Run -->|Async Events| PubSub[Cloud Pub/Sub]
    PubSub -->|Trigger| EventArc[Eventarc]
    EventArc -->|Process| Worker[Cloud Run Worker]
    Worker -->|Store Artifacts| GCS[(Cloud Storage Bucket)]
```""",
        "multi_region_db": """```mermaid
graph TD
    RegionA[us-central1 Client] -->|Read/Write| SpannerA[(Spanner Leader Region A)]
    RegionB[us-east4 Client] -->|Read-Only Replica| SpannerB[(Spanner Replica Region B)]
    RegionC[europe-west1 Client] -->|Read-Only Replica| SpannerC[(Spanner Replica Region C)]
    SpannerA ===|Synchronous Replication| SpannerB
    SpannerA ===|Synchronous Replication| SpannerC
```"""
    }

    selected = diagrams.get(topology_type.lower(), diagrams["rag_pipeline"])
    return f"### 📐 {system_name} Architecture Diagram\n\n{selected}"


def generate_scoping_document(project_name: str, primary_objective: str) -> str:
    """Generates a structured SCOPE.md document for enterprise cloud projects."""
    return f"""# SCOPE.md: {project_name}

## 1. Executive Summary
**Project Name**: {project_name}
**Primary Objective**: {primary_objective}

## 2. In-Scope Capabilities
- **Architecture**: Multi-region resilience with zero-trust network boundaries.
- **Data Governance**: CMEK (Customer Managed Encryption Keys) & VPC Service Controls.
- **Monitoring & SRE**: P99 SLA targets < 50ms, automated Cloud Logging & Alerting.

## 3. Non-Negotiable Principles
1. **Infrastructure as Code**: All GCP resources must be provisioned via Terraform.
2. **Identity First**: No hardcoded API keys; all auth via Service Account Impersonation & ADC.
3. **Cost Control**: Automated budget alerts set at 50%, 80%, and 100% threshold.

## 4. Deliverables
- [x] Architecture Topology & Mermaid Diagrams
- [x] Technical Design Document (`SPEC.md`)
- [x] Production Terraform Stack
"""


def generate_terraform_stack(service_name: str, region: str = "us-central1") -> str:
    """Generates production-ready Terraform code for GCP resources."""
    return f"""```hcl
# Terraform configuration for {service_name}
terraform {{
  required_version = ">= 1.5.0"
  required_providers {{
    google = {{
      source  = "hashicorp/google"
      version = "~> 5.0"
    }}
  }}
}}

provider "google" {{
  region = "{region}"
}}

# Cloud Run Service Definition
resource "google_cloud_run_v2_service" "{service_name.lower().replace('-', '_')}" {{
  name     = "{service_name}"
  location = "{region}"
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {{
    scaling {{
      min_instance_count = 1
      max_instance_count = 10
    }}
    containers {{
      image = "gcr.io/cloudrun/hello"
      resources {{
        limits = {{
          cpu    = "2"
          memory = "4Gi"
        }}
      }}
    }}
  }}
}}

# Output Service URL
output "service_url" {{
  value       = google_cloud_run_v2_service.{service_name.lower().replace('-', '_')}.uri
  description = "The URL of the deployed Cloud Run service"
}}
```"""


def format_a2ui_response(title: str, summary: str, actions: List[Dict[str, str]]) -> Dict[str, Any]:
    """Formats a response into an A2UI JSON payload for Gemini Enterprise UI rendering."""
    return {
        "mimeType": "application/a2ui+json",
        "a2uiVersion": "v0.8",
        "components": [
            {
                "type": "Card",
                "title": title,
                "children": [
                    {"type": "Text", "content": summary, "style": "body1"},
                    {
                        "type": "Row",
                        "children": [
                            {
                                "type": "Button",
                                "label": action["label"],
                                "actionId": action["actionId"],
                                "primary": action.get("primary", False)
                            }
                            for action in actions
                        ]
                    }
                ]
            }
        ]
    }
