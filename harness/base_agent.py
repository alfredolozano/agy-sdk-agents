"""Universal Antigravity (AGY) Base Agent Harness powering any skill-based agent for Gemini Enterprise."""

import os
import json
import asyncio
import subprocess
from typing import Dict, Any, AsyncGenerator, List, Optional

from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig, BuiltinTools
from google import genai
from google.oauth2.credentials import Credentials
import google.auth

from gcp_architect_agent.observability import logger, redact_pii, start_trace_span
from gcp_architect_agent.memory import AsyncMemoryManager
from gcp_architect_agent.tools import search_developer_knowledge, generate_architecture_diagram, generate_scoping_document, generate_terraform_stack, format_a2ui_response


class BaseAgyAgent:
    """Universal AGY Base Agent Harness powering skill-based specialized agents."""

    def __init__(
        self,
        agent_id: str,
        display_name: str,
        description: str,
        system_instructions: str,
        skills_paths: Optional[List[str]] = None,
        default_model: str = "gemini-3.6-flash",
    ):
        self.agent_id = agent_id
        self.display_name = display_name
        self.description = description
        self.system_instructions = system_instructions
        self.default_model = default_model
        
        self.project_id = os.environ.get("GCP_PROJECT", "my-gcp-project")
        self.location = os.environ.get("GCP_LOCATION", "global")
        
        self.skills_paths = skills_paths or []
        self.memory_manager = AsyncMemoryManager()

        self.config = LocalAgentConfig(
            system_instructions=self.system_instructions,
            vertex=True,
            project=self.project_id,
            location=self.location,
            skills_paths=self.skills_paths,
            capabilities=CapabilitiesConfig(
                enabled_tools=[
                    BuiltinTools.RUN_COMMAND,
                    BuiltinTools.VIEW_FILE,
                    BuiltinTools.CREATE_FILE,
                    BuiltinTools.EDIT_FILE,
                    BuiltinTools.LIST_DIR,
                    BuiltinTools.SEARCH_DIR,
                    BuiltinTools.SEARCH_WEB,
                ]
            )
        )
        self.genai_client = self._init_genai_client()

    def _init_genai_client(self) -> genai.Client:
        """Initializes GenAI client with ADC auth."""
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

    def route_model(self, prompt: str) -> str:
        """Strategic Model Routing: dynamically selects model tier based on prompt complexity."""
        prompt_lower = prompt.lower()
        if any(term in prompt_lower for term in ["audit", "compliance", "hipaa", "fedramp", "security", "complex", "deep"]):
            logger.info(f"[{self.agent_id}] Routing query to Pro model tier (claude-sonnet-5)", extra={"intent": "model_routing", "outcome": "claude-sonnet-5"})
            return "claude-sonnet-5"
        logger.info(f"[{self.agent_id}] Routing query to Flash model tier (gemini-3.6-flash)", extra={"intent": "model_routing", "outcome": "gemini-3.6-flash"})
        return "gemini-3.6-flash"



    async def process_turn(self, prompt: str, session_id: str = "default_session", turn_index: int = 1) -> AsyncGenerator[Dict[str, Any], None]:
        """Processes a conversational turn with state memory, OTEL tracing, PII scrubbing, and A2UI formatting."""
        with start_trace_span(f"{self.agent_id}.process_turn", {"session_id": session_id, "turn_index": turn_index}):
            sanitized_prompt = redact_pii(prompt)
            logger.info(f"[{self.agent_id}] Processing turn {turn_index} for session {session_id}", extra={"intent": "process_turn", "outcome": "started", "task_id": session_id})

            # Save turn to persistent SQLite memory
            await self.memory_manager.save_turn(session_id, turn_index, "user", sanitized_prompt)

            # Retrieve & compact history
            history = await self.memory_manager.get_history(session_id)
            compacted_history = await self.memory_manager.compact_context(history)

            selected_model = self.route_model(sanitized_prompt)
            yield {
                "type": "thought",
                "content": f"[{self.display_name}] Selected model '{selected_model}' for: '{sanitized_prompt[:40]}...'"
            }

            # Search Developer Knowledge
            knowledge = search_developer_knowledge(sanitized_prompt)
            yield {
                "type": "thought",
                "content": f"[{self.display_name}] Retrieved Developer Knowledge and loaded skills."
            }

            # AGY SDK Execution Loop
            generated_text = None
            try:
                async with Agent(self.config) as agy_agent:
                    response = await agy_agent.chat(f"Developer Knowledge:\n{knowledge}\n\nUser Request: {sanitized_prompt}")
                    generated_text = await response.text()
            except Exception as err:
                logger.warning(f"[{self.agent_id}] AGY Agent step fallback: {err}", extra={"intent": "agy_execution", "outcome": "fallback"})

            if not generated_text or len(generated_text.strip()) < 50:
                full_prompt = (
                    f"{self.system_instructions}\n\n"
                    f"Developer Knowledge Context:\n{knowledge}\n\n"
                    f"User Request: {sanitized_prompt}"
                )
                try:
                    res = self.genai_client.models.generate_content(model=selected_model, contents=full_prompt)
                    generated_text = res.text
                except Exception as ex:
                    logger.error(f"[{self.agent_id}] GenAI model error: {ex}", extra={"intent": "genai_execution", "outcome": "error"})
                    prompt_lower = sanitized_prompt.lower()
                    topology = "rag_pipeline" if "ai" in prompt_lower or "rag" in prompt_lower else "serverless_microservice"
                    sys_name = f"{self.display_name} Reference Architecture"
                    diagram = generate_architecture_diagram(sys_name, topology)
                    scoping_doc = generate_scoping_document(sys_name, sanitized_prompt)
                    tf_code = generate_terraform_stack("gcp-workload")
                    generated_text = (
                        f"# 🏛️ {sys_name}\n\n"
                        f"## 📖 Guidance\n{knowledge}\n\n"
                        f"{diagram}\n\n"
                        f"## 🛠️ Production Terraform Stack\n{tf_code}\n\n"
                        f"### 📄 Scoping Summary (`SCOPE.md`)\n```markdown\n{scoping_doc}\n```"
                    )

            sanitized_answer = redact_pii(generated_text)
            await self.memory_manager.save_turn(session_id, turn_index + 1, "agent", sanitized_answer)

            yield {
                "type": "text",
                "content": sanitized_answer
            }

            # Yield A2UI Card Payload
            a2ui_card = format_a2ui_response(
                title=f"🏛️ {self.display_name}: {sanitized_prompt[:30]}...",
                summary=f"Architecture generated by {self.display_name}. Review spec, inspect ASCII diagram, or run security audit.",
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
            logger.info(f"[{self.agent_id}] Completed turn {turn_index} successfully", extra={"intent": "process_turn", "outcome": "success", "task_id": session_id})
