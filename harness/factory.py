"""Agent Factory module for dynamically creating and registering skill-based AGY agents."""

import os
import json
import logging
from typing import Dict, List, Optional, Any

from .base_agent import BaseAgyAgent

logger = logging.getLogger("AgentFactory")
CONFIG_PATH = os.environ.get("AGENTS_CONFIG_PATH", os.path.join(os.path.dirname(__file__), "..", "agents.config.json"))


class AgentFactory:
    """Dynamic Agent Factory managing skill-based agents for Gemini Enterprise."""

    def __init__(self, config_path: str = CONFIG_PATH):
        self.config_path = config_path
        self._registry: Dict[str, Dict[str, Any]] = {}
        self._agent_instances: Dict[str, BaseAgyAgent] = {}
        self.load_configurations()

    def load_configurations(self):
        """Loads specialized agent configurations from JSON file or default registry."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r") as f:
                    configs = json.load(f)
                    for item in configs:
                        self._registry[item["agent_id"]] = item
                logger.info(f"Loaded {len(self._registry)} agent configurations from {self.config_path}")
                return
            except Exception as err:
                logger.warning(f"Failed to read agent config file {self.config_path}: {err}")

        # Default Registered Agents
        self.register_agent_spec(
            agent_id="gcp_architect",
            display_name="Principal GCP Solutions Architect",
            description="Expert GCP Architect agent powered by AGY SDK & Developer Knowledge. Answers production GCP queries, generates ASCII architecture diagrams, SCOPE/SPEC docs, and Terraform code.",
            system_instructions=(
                "You are the Principal GCP Solutions Architect Agent (@GCPArchitect). "
                "Provide enterprise-grade GCP solutions with executive summary, ASCII topology maps, Terraform HCL, and SCOPE.md specs."
            ),
            skill_ids=["gcp-architecture-designer", "terraform-generator", "a2ui-builder"]
        )

        self.register_agent_spec(
            agent_id="security_auditor",
            display_name="Cloud Security & Compliance Auditor",
            description="Specialized GCP Security Agent evaluating VPC Service Controls, CMEK key rotation, IAM Workload Identity, HIPAA, and FedRAMP High boundaries.",
            system_instructions=(
                "You are the Cloud Security & Compliance Auditor Agent (@SecurityAuditor). "
                "Audit infrastructure for zero-trust perimeters, CMEK encryption, IAM least privilege, and compliance boundaries."
            ),
            skill_ids=["gcp-architecture-designer", "a2ui-builder"]
        )

        self.register_agent_spec(
            agent_id="data_engineer",
            display_name="Data Mesh & Analytics Architect",
            description="Specialized Data Engineering Agent designing BigQuery Data Canvas, Dataproc Serverless, Pub/Sub event streams, and Cloud Spanner data pipelines.",
            system_instructions=(
                "You are the Data Mesh & Analytics Architect Agent (@DataEngineer). "
                "Design enterprise data pipelines, BigQuery data mesh topologies, and streaming analytics."
            ),
            skill_ids=["gcp-architecture-designer", "terraform-generator", "a2ui-builder"]
        )

    def register_agent_spec(
        self,
        agent_id: str,
        display_name: str,
        description: str,
        system_instructions: str,
        skill_ids: Optional[List[str]] = None,
        default_model: str = "gemini-3.6-flash"
    ):
        """Registers a new agent specification in the factory."""
        self._registry[agent_id] = {
            "agent_id": agent_id,
            "display_name": display_name,
            "description": description,
            "system_instructions": system_instructions,
            "skill_ids": skill_ids or [],
            "default_model": default_model
        }

    def get_agent(self, agent_id: str = "gcp_architect") -> BaseAgyAgent:
        """Retrieves or instantiates a specialized agent by ID."""
        if agent_id in self._agent_instances:
            return self._agent_instances[agent_id]

        spec = self._registry.get(agent_id)
        if not spec:
            logger.warning(f"Agent '{agent_id}' not found in registry. Defaulting to 'gcp_architect'.")
            spec = self._registry.get("gcp_architect")

        base_skills_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "skills"))
        skills_paths = []
        for s_id in spec.get("skill_ids", []):
            sp = os.path.join(base_skills_dir, s_id)
            if os.path.exists(sp):
                skills_paths.append(sp)
        if os.path.exists(base_skills_dir):
            skills_paths.append(base_skills_dir)

        agent = BaseAgyAgent(
            agent_id=spec["agent_id"],
            display_name=spec["display_name"],
            description=spec["description"],
            system_instructions=spec["system_instructions"],
            skills_paths=skills_paths,
            default_model=spec.get("default_model", "gemini-3.6-flash")
        )

        self._agent_instances[agent_id] = agent
        return agent

    def list_agents(self) -> List[Dict[str, Any]]:
        """Returns metadata for all registered agents."""
        return list(self._registry.values())
