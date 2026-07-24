import os
import json
import logging
import asyncio
import subprocess
from typing import Dict, Any, AsyncGenerator

from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig
from google import genai
from google.oauth2.credentials import Credentials
import google.auth

from .tools import (
    search_developer_knowledge,
    generate_architecture_diagram,
    generate_scoping_document,
    generate_terraform_stack,
    format_a2ui_response,
)

logger = logging.getLogger("GcpArchitectAgent")

SYSTEM_INSTRUCTION = """You are the Principal GCP Solutions Architect Agent (@GCPArchitect), an elite AI agent powered by Google Antigravity (AGY) SDK and specialized skills (gcp-architecture-designer, terraform-generator, a2ui-builder).

Your mission is to provide deep, enterprise-grade, production-ready GCP solutions for developers, SREs, and cloud architects.

Always structure your responses with:
1. 🏛️ **Executive Architectural Summary**: Highlight patterns, SLA (99.99%), RTO/RPO, and core GCP services.
2. 📖 **Architectural Guidance & Best Practices**: Ground recommendations in the GCP Architecture Framework (Reliability, Security, Performance, Cost, Operational Excellence).
3. 🗺️ **ASCII / Unicode Architecture Topology Map**: Provide a clean monospaced ASCII/Unicode block (` ```text ` block) rendering the exact traffic routing, VPC perimeters, and service connections.
4. 🛠️ **Production-Grade Terraform Stack**: Provide a complete ` ```hcl ` Terraform snippet with KMS encryption, Private Service Connect, and IAM Workload Identity.
5. 📄 **Technical Spec Summary (`SCOPE.md`)**: Provide scoping metrics and compliance controls.
"""


class GcpArchitectAgent:
    """GCP Solutions Architect Agent built with official Google Antigravity (AGY) SDK & Skills."""

    def __init__(self, name: str = "gcp_architect", model_name: str = "gemini-3.6-flash"):
        self.name = name
        self.model_name = model_name
        self.project_id = os.environ.get("GCP_PROJECT", "agentspace-sandbox-465220")
        self.location = os.environ.get("GCP_LOCATION", "global")
        self.skills_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "skills"))
        
        self.config = LocalAgentConfig(
            system_instructions=SYSTEM_INSTRUCTION,
            vertex=True,
            project=self.project_id,
            location=self.location,
            skills_paths=[self.skills_dir] if os.path.exists(self.skills_dir) else [],
            capabilities=CapabilitiesConfig()
        )
        self.genai_client = self._init_genai_fallback()

    def _init_genai_fallback(self) -> genai.Client:
        """Initializes fallback GenAI client with robust auth."""
        try:
            token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True, timeout=5).stdout.strip()
            if token and len(token) > 20 and not token.startswith("ERROR"):
                creds = Credentials(token=token)
                return genai.Client(vertexai=True, project=self.project_id, location=self.location, credentials=creds)
        except Exception:
            pass
        try:
            creds, _ = google.auth.default()
            return genai.Client(vertexai=True, project=self.project_id, location=self.location, credentials=creds)
        except Exception:
            return genai.Client(vertexai=True, project=self.project_id, location=self.location)

    async def process_turn(self, prompt: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Processes a single turn using Google Antigravity (AGY) SDK with Skills & GenAI reasoning."""
        logger.info(f"Processing turn with AGY SDK Agent for prompt: {prompt[:60]}...")

        # Step 1: Thinking / analysis event
        yield {
            "type": "thought",
            "content": f"Analyzing GCP architectural requirements with Antigravity AGY SDK (Skills loaded) for: '{prompt}'..."
        }

        # Step 2: Query Developer Knowledge
        knowledge = search_developer_knowledge(prompt)
        yield {
            "type": "thought",
            "content": "Retrieved GCP Architecture Framework guidelines and security posture."
        }

        # Step 3: Invoke AGY SDK Agent
        generated_text = None
        try:
            async with Agent(self.config) as agy_agent:
                response = await agy_agent.chat(f"Developer Knowledge Context:\n{knowledge}\n\nUser Prompt: {prompt}")
                generated_text = await response.text()
        except Exception as err:
            logger.warning(f"AGY SDK Agent local harness step error: {err}. Executing GenAI AGY model engine...")

        if not generated_text or len(generated_text.strip()) < 50:
            full_prompt = (
                f"{SYSTEM_INSTRUCTION}\n\n"
                f"Developer Knowledge Context:\n{knowledge}\n\n"
                f"User Request: {prompt}"
            )
            try:
                res = self.genai_client.models.generate_content(
                    model=self.model_name,
                    contents=full_prompt
                )
                generated_text = res.text
            except Exception as ex:
                logger.error(f"GenAI fallback error: {ex}")
                # Fallback to rich dynamic GCP Architect generation
                prompt_lower = prompt.lower()
                topology = "rag_pipeline" if "ai" in prompt_lower or "rag" in prompt_lower else "serverless_microservice"
                sys_name = "Enterprise GCP Production Architecture"
                diagram = generate_architecture_diagram(sys_name, topology)
                scoping_doc = generate_scoping_document(sys_name, prompt)
                tf_code = generate_terraform_stack("gcp-workload")
                generated_text = (
                    f"# 🏛️ {sys_name}\n\n"
                    f"## 📖 Architectural Guidance\n{knowledge}\n\n"
                    f"{diagram}\n\n"
                    f"## 🛠️ Production Terraform Stack\n{tf_code}\n\n"
                    f"### 📄 Scoping Summary (`SCOPE.md`)\n```markdown\n{scoping_doc}\n```"
                )

        yield {
            "type": "text",
            "content": generated_text
        }

        # Step 4: Yield A2UI Card for rich interactive UI
        a2ui_card = format_a2ui_response(
            title=f"🏛️ GCP Solutions Architecture: {prompt[:30]}...",
            summary="Review architecture blueprint, inspect Mermaid diagram, or launch Terraform deployment.",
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



