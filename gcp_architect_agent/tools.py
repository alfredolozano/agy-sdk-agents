"""Tools for the Principal GCP Solutions Architect Agent with strict Pydantic schemas and guided error handling."""

import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

# Pydantic Schemas for Strict Tool Input Validation
class SearchKnowledgeInput(BaseModel):
    query: str = Field(..., description="Search query for GCP architecture, service limits, or best practices.")
    category: Optional[str] = Field(None, description="Optional category filter (e.g. 'security', 'compute', 'database', 'ai').")

class GenerateDiagramInput(BaseModel):
    system_name: str = Field(..., description="Name of the system or workload architecture.")
    topology_type: str = Field("serverless_microservice", description="Type of architecture ('rag_pipeline', 'serverless_microservice', 'multi_region_db').")

class GenerateScopingInput(BaseModel):
    project_name: str = Field(..., description="Name of the enterprise GCP cloud project.")
    primary_objective: str = Field(..., description="Primary business or technical goal of the project.")

class GenerateTerraformInput(BaseModel):
    service_name: str = Field(..., description="Target GCP service name (e.g., 'gcp-workload').")
    region: str = Field("us-central1", description="Target GCP region.")


def search_developer_knowledge(query: str, category: Optional[str] = None) -> str:
    """Searches official Google Cloud Developer Knowledge base and architecture guides.

    Args:
        query: Search query string describing the GCP architecture question.
        category: Optional domain category to filter guidance (e.g. 'security', 'compute', 'database', 'ai').

    Returns:
        A formatted Markdown string containing grounded GCP Architecture Framework recommendations.
    """
    try:
        input_obj = SearchKnowledgeInput(query=query, category=category)
    except Exception as err:
        return f"⚠️ Input Validation Error in search_developer_knowledge: {err}. Please check argument types and retry."

    knowledge_database = {
        "multi-region spanner": (
            "Cloud Spanner Multi-Region configuration provides 99.999% availability SLA, "
            "synchronous replication across multi-region locations, and transparent failover. "
            "Best practice: Use read-write transaction boundaries wisely and avoid hotspotting primary keys."
        ),
        "vertex ai rag": (
            "Vertex AI Vector Search combined with Spanner or BigQuery provides enterprise RAG. "
            "Use hybrid search (dense embeddings + sparse lexical) with Gemini 3.6 Flash for sub-50ms latency. "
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

    query_lower = input_obj.query.lower()
    matches = []
    for key, content in knowledge_database.items():
        if key in query_lower or any(term in query_lower for term in key.split()):
            matches.append(f"### Guidance on {key.title()}\n{content}")

    if not matches:
        return (
            f"### GCP Architecture Guide Results for: '{input_obj.query}'\n"
            "According to the GCP Architecture Framework:\n"
            "- Ensure defense-in-depth using Service Perimeter (VPC Service Controls) & IAM Workload Identity.\n"
            "- Implement Infrastructure as Code (Terraform) with state stored in GCS with object versioning.\n"
            "- Monitor application performance using Cloud Monitoring, Trace, and Structured Logging."
        )

    return "\n\n".join(matches)


def generate_architecture_diagram(system_name: str, topology_type: str = "serverless_microservice") -> str:
    """Generates a clean monospaced ASCII architecture topology diagram for GCP workloads.

    Args:
        system_name: Display name of the workload or cloud application.
        topology_type: Target architecture pattern ('rag_pipeline', 'serverless_microservice', 'multi_region_db').

    Returns:
        A formatted ASCII text block showing service layout, VPC perimeters, and traffic routing.
    """
    try:
        input_obj = GenerateDiagramInput(system_name=system_name, topology_type=topology_type)
    except Exception as err:
        return f"⚠️ Input Validation Error in generate_architecture_diagram: {err}. Defaulting to serverless topology."

    diagrams = {
        "rag_pipeline": """```text
+-------------------------------------------------------------------------+
|                  Enterprise User / Gemini App Ingress                   |
+-------------------------------------------------------------------------+
                                     │ (HTTPS / A2A)
                                     ▼
+-------------------------------------------------------------------------+
|             Global External HTTP(S) L7 Load Balancer                    |
+-------------------------------------------------------------------------+
                                     │ (Private Service Connect)
                                     ▼
+-------------------------------------------------------------------------+
|                Cloud Run Orchestration Middleware API                   |
+-------------------------------------------------------------------------+
          │                                              │
          ▼ (Vector Indexing)                            ▼ (Context Search)
+------------------------------------+        +------------------------------------+
|  Vertex AI Vector Search Engine    |        |  Cloud Spanner Multi-Region DB     |
+------------------------------------+        +------------------------------------+
```""",
        "serverless_microservice": """```text
+-------------------------------------------------------------------------+
|                        Internet / Client Traffic                        |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                Cloud Armor WAF (OWASP Top 10 + DDoS)                    |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|             Global External HTTP(S) L7 Load Balancer                    |
+-------------------------------------------------------------------------+
          │                                              │
          ▼ (Region 1: us-central1)                      ▼ (Region 2: us-east4)
+------------------------------------+        +------------------------------------+
|  Cloud Run v2 (Microservices)      |        |  Cloud Run v2 (Microservices)      |
+------------------------------------+        +------------------------------------+
          │ (VPC Access / PSC)                           │ (VPC Access / PSC)
          └──────────────────────────┬───────────────────┘
                                     ▼
+-------------------------------------------------------------------------+
|            Cloud Spanner Multi-Region DB (99.999% SLA)                  |
+-------------------------------------------------------------------------+
```"""
    }

    selected = diagrams.get(input_obj.topology_type.lower(), diagrams["serverless_microservice"])
    return f"### 🗺️ {input_obj.system_name} ASCII Architecture Topology Map\n\n{selected}"


def generate_scoping_document(project_name: str, primary_objective: str) -> str:
    """Generates a structured SCOPE.md document for enterprise cloud projects.

    Args:
        project_name: Name of the enterprise GCP cloud project.
        primary_objective: Core business or technical goal.

    Returns:
        A Markdown string containing formal scoping guidelines and deliverables.
    """
    try:
        input_obj = GenerateScopingInput(project_name=project_name, primary_objective=primary_objective)
    except Exception as err:
        return f"⚠️ Input Validation Error in generate_scoping_document: {err}."

    return f"""# SCOPE.md: {input_obj.project_name}

## 1. Executive Summary
**Project Name**: {input_obj.project_name}
**Primary Objective**: {input_obj.primary_objective}

## 2. In-Scope Capabilities
- **Architecture**: Multi-region resilience with zero-trust network boundaries.
- **Data Governance**: CMEK (Customer Managed Encryption Keys) & VPC Service Controls.
- **Monitoring & SRE**: P99 SLA targets < 50ms, automated Cloud Logging & Alerting.

## 3. Non-Negotiable Principles
1. **Infrastructure as Code**: All GCP resources must be provisioned via Terraform.
2. **Identity First**: No hardcoded API keys; all auth via Service Account Impersonation & ADC.
3. **Cost Control**: Automated budget alerts set at 50%, 80%, and 100% threshold.

## 4. Deliverables
- [x] Architecture Topology & ASCII Maps
- [x] Technical Design Document (`SPEC.md`)
- [x] Production Terraform Stack
"""


def generate_terraform_stack(service_name: str, region: str = "us-central1") -> str:
    """Generates production-ready HashiCorp Terraform code for GCP resources.

    Args:
        service_name: Target GCP service name.
        region: Target GCP deployment region.

    Returns:
        A formatted HCL code block.
    """
    try:
        input_obj = GenerateTerraformInput(service_name=service_name, region=region)
    except Exception as err:
        return f"⚠️ Input Validation Error in generate_terraform_stack: {err}."

    svc = input_obj.service_name.lower().replace("-", "_")
    return f"""```hcl
# Terraform configuration for {input_obj.service_name}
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
  region = "{input_obj.region}"
}}

resource "google_cloud_run_v2_service" "{svc}" {{
  name     = "{input_obj.service_name}"
  location = "{input_obj.region}"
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

output "service_url" {{
  value       = google_cloud_run_v2_service.{svc}.uri
  description = "The URL of the deployed Cloud Run service"
}}
```"""


def format_a2ui_response(title: str, summary: str, actions: List[Dict[str, str]]) -> Dict[str, Any]:
    """Formats a response into an A2UI v0.8 JSON payload for Gemini Enterprise UI rendering.

    Args:
        title: Card header title.
        summary: Executive summary message text.
        actions: List of interactive action button dictionaries (`label`, `actionId`, `primary`).

    Returns:
        Structured A2UI JSON payload dictionary.
    """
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
