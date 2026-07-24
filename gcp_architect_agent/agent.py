import os
import json
import logging
import subprocess
from typing import Dict, Any, AsyncGenerator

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
    """AGY SDK-powered GCP Solutions Architect Agent powered by Gemini 2.5 Flash."""

    def __init__(self, name: str = "gcp_architect", model_name: str = "gemini-2.5-flash"):
        self.name = name
        self.model_name = model_name
        self.project_id = os.environ.get("GCP_PROJECT", "agentspace-sandbox-465220")
        self.client = self._init_client()

    def _init_client(self) -> genai.Client:
        """Initializes genai.Client with robust auth credential resolution."""
        # 1. Prioritize active gcloud access token for local development
        try:
            token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True, timeout=5).stdout.strip()
            if token and len(token) > 20 and not token.startswith("ERROR"):
                creds = Credentials(token=token)
                return genai.Client(vertexai=True, project=self.project_id, location="us-central1", credentials=creds)
        except Exception as e:
            logger.debug(f"gcloud token lookup skipped: {e}")

        # 2. Default Application Credentials for Cloud Run runtime
        try:
            creds, _ = google.auth.default()
            return genai.Client(vertexai=True, project=self.project_id, location="us-central1", credentials=creds)
        except Exception as e:
            logger.error(f"GenAI Client fallback: {e}")
            return genai.Client(vertexai=True, project=self.project_id, location="us-central1")


    async def process_turn(self, prompt: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Processes a single conversational turn, generating dynamic responses via Gemini 2.5 Flash."""
        logger.info(f"Processing turn with Gemini 2.5 Flash for prompt: {prompt[:60]}...")

        # Step 1: Thinking / analysis event
        yield {
            "type": "thought",
            "content": f"Analyzing GCP architectural requirements with Gemini 2.5 Flash for: '{prompt}'..."
        }

        # Step 2: Query Developer Knowledge
        knowledge = search_developer_knowledge(prompt)
        yield {
            "type": "thought",
            "content": "Retrieved GCP Architecture Framework guidelines."
        }

        # Step 3: Invoke Gemini model dynamically
        full_prompt = (
            f"{SYSTEM_INSTRUCTION}\n\n"
            f"Developer Knowledge Context:\n{knowledge}\n\n"
            f"User Prompt: {prompt}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=full_prompt
            )
            generated_text = response.text
        except Exception as err:
            logger.error(f"Gemini model generation error: {err}")
            generated_text = (
                f"# 🏛️ GCP Architectural Recommendation\n\n"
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

