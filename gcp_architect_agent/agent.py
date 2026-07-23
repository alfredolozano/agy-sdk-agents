"""Principal GCP Solutions Architect Agent Implementation."""

import json
import logging
from typing import Dict, Any, AsyncGenerator

from .tools import (
    search_developer_knowledge,
    generate_architecture_diagram,
    generate_scoping_document,
    generate_terraform_stack,
    format_a2ui_response,
)

logger = logging.getLogger("GcpArchitectAgent")

SYSTEM_INSTRUCTION = """You are the Principal GCP Solutions Architect Agent (@GCPArchitect) for Gemini Enterprise.
Your mission is to guide enterprise developers, SREs, and architects in designing, scoping, auditing, and deploying production-grade Google Cloud Platform (GCP) architectures.

Guidelines:
1. Always base recommendations on the GCP Architecture Framework (Reliability, Security, Performance, Cost, Operational Excellence).
2. For architectural queries, provide:
   - A clear executive summary.
   - An interactive Mermaid architecture diagram.
   - Key non-negotiable architectural principles (IaC, IAM, CMEK, VPC-SC).
   - Terraform Infrastructure as Code snippet.
3. Utilize A2UI payloads where interactive buttons or cards add value to the Gemini Enterprise chat interface.
"""

class GcpArchitectAgent:
    """AGY SDK-powered GCP Solutions Architect Agent."""

    def __init__(self, name: str = "gcp_architect", model_name: str = "gemini-3.5-flash"):
        self.name = name
        self.model_name = model_name

    async def process_turn(self, prompt: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Processes a single conversational turn from A2A, streaming responses and A2UI payloads."""
        prompt_lower = prompt.lower()
        
        logger.info(f"Processing turn for prompt: {prompt[:60]}...")

        # Step 1: Initial thinking / analysis step
        yield {
            "type": "thought",
            "content": f"Analyzing GCP architectural requirements for: '{prompt}'..."
        }

        # Step 2: Query Developer Knowledge
        knowledge = search_developer_knowledge(prompt)
        yield {
            "type": "thought",
            "content": "Retrieved GCP Architecture Framework guidelines and documentation."
        }

        # Step 3: Determine topology and generate diagrams/specs
        if "rag" in prompt_lower or "vector" in prompt_lower or "ai" in prompt_lower:
            topology = "rag_pipeline"
            sys_name = "Enterprise Multi-Region RAG Architecture"
        elif "microservice" in prompt_lower or "serverless" in prompt_lower:
            topology = "serverless_microservice"
            sys_name = "Resilient Serverless Microservices Topology"
        elif "spanner" in prompt_lower or "database" in prompt_lower or "multi-region" in prompt_lower:
            topology = "multi_region_db"
            sys_name = "Cloud Spanner Multi-Region Global Database"
        else:
            topology = "rag_pipeline"
            sys_name = "GCP Enterprise Production Blueprint"

        diagram = generate_architecture_diagram(sys_name, topology)
        scoping_doc = generate_scoping_document(sys_name, prompt)
        terraform_code = generate_terraform_stack("gcp-architect-workload")

        # Step 4: Stream text content with diagram and specs
        text_response = (
            f"# 🏛️ {sys_name}\n\n"
            f"Here is the recommended production architecture grounded in official GCP best practices.\n\n"
            f"## 📖 Architectural Guidance\n{knowledge}\n\n"
            f"{diagram}\n\n"
            f"## 🛠️ Production Terraform Snippet\n{terraform_code}\n\n"
            f"---\n"
            f"### 📄 Scoping Summary (`SCOPE.md`)\n```markdown\n{scoping_doc}\n```"
        )

        yield {
            "type": "text",
            "content": text_response
        }

        # Step 5: Yield A2UI Card for rich interactive UI in Gemini Enterprise
        a2ui_card = format_a2ui_response(
            title=f"🏛️ {sys_name}",
            summary="Review technical design, inspect Mermaid diagram, or launch Terraform deployment.",
            actions=[
                {"label": "📄 View Technical Spec", "actionId": "view_spec", "primary": True},
                {"label": "⚡ Deploy Terraform", "actionId": "deploy_tf", "primary": False},
                {"label": "🔒 Security Audit", "actionId": "run_audit", "primary": False}
            ]
        )

        yield {
            "type": "a2ui",
            "payload": a2ui_card
        }
