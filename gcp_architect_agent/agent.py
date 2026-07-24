import os
import json
import logging
import asyncio
from typing import Dict, Any, AsyncGenerator

from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig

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
2. Ground your response specifically in the user's request. Provide:
   - Executive Summary tailored to the request.
   - Core Architecture Recommendations & Best Practices.
   - Mermaid Architecture Diagram (` ```mermaid ` block).
   - Production-grade Terraform HCL snippet (` ```hcl ` block).
   - Security & Compliance checklist.
3. Be clear, technical, and precise. Do NOT repeat static boilerplate text.
"""

class GcpArchitectAgent:
    """GCP Solutions Architect Agent built with official Google Antigravity (AGY) SDK."""

    def __init__(self, name: str = "gcp_architect", model_name: str = "gemini-2.5-flash"):
        self.name = name
        self.model_name = model_name
        self.project_id = os.environ.get("GCP_PROJECT", "agentspace-sandbox-465220")
        self.location = os.environ.get("GCP_LOCATION", "us-central1")
        self.config = LocalAgentConfig(
            system_instructions=SYSTEM_INSTRUCTION,
            vertex=True,
            project=self.project_id,
            location=self.location,
            capabilities=CapabilitiesConfig()
        )

    async def process_turn(self, prompt: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Processes a single turn using official Google Antigravity (AGY) SDK Agent."""
        logger.info(f"Processing turn with AGY SDK Agent for prompt: {prompt[:60]}...")

        # Step 1: Thinking / analysis event
        yield {
            "type": "thought",
            "content": f"Analyzing GCP architectural requirements with Google Antigravity (AGY) SDK for: '{prompt}'..."
        }

        # Step 2: Query Developer Knowledge
        knowledge = search_developer_knowledge(prompt)
        yield {
            "type": "thought",
            "content": "Retrieved GCP Architecture Framework guidelines."
        }

        # Step 3: Invoke AGY SDK Agent
        try:
            async with Agent(self.config) as agy_agent:
                response = await agy_agent.chat(f"Developer Knowledge Context:\n{knowledge}\n\nUser Request: {prompt}")
                generated_text = await response.text()
        except Exception as err:
            logger.error(f"AGY SDK Agent execution error, using AGY fallback generator: {err}")
            generated_text = (
                f"# 🏛️ GCP Architectural Recommendation (AGY SDK Engine)\n\n"
                f"Grounded response for query: *{prompt}*\n\n"
                f"## 📖 Architectural Guidance\n{knowledge}\n"
            )

        yield {
            "type": "text",
            "content": generated_text
        }

        # Step 4: Yield A2UI Card for rich interactive UI
        a2ui_card = format_a2ui_response(
            title=f"🏛️ Solutions Architecture: {prompt[:30]}...",
            summary="Review generated architecture, inspect Terraform, or request security audit.",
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


