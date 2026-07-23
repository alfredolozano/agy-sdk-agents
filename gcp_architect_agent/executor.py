"""A2A Protocol Executor Bridge for GCP Architect Agent."""

import json
import uuid
import logging
from typing import Dict, Any, AsyncGenerator

from .agent import GcpArchitectAgent

logger = logging.getLogger("A2AExecutor")

class AgyAgentToA2AExecutor:
    """Bridge connecting A2A JSON-RPC requests to AGY GcpArchitectAgent execution."""

    def __init__(self, agent: GcpArchitectAgent):
        self.agent = agent
        self.tasks: Dict[str, Dict[str, Any]] = {}

    async def execute_task_stream(self, task_id: Optional_str, user_prompt: str) -> AsyncGenerator[str, None]:
        """Streams A2A formatted event chunks (NDJSON / SSE style) to caller."""
        if not task_id:
            task_id = str(uuid.uuid4())

        self.tasks[task_id] = {
            "id": task_id,
            "status": "WORKING",
            "prompt": user_prompt
        }

        # Yield Initial Task Created Status
        task_update = {
            "jsonrpc": "2.0",
            "method": "tasks/update",
            "params": {
                "id": task_id,
                "status": "WORKING",
                "statusMessage": "Agent initialized and analyzing request..."
            }
        }
        yield json.dumps(task_update) + "\n"

        async for item in self.agent.process_turn(user_prompt):
            if item["type"] == "thought":
                evt = {
                    "jsonrpc": "2.0",
                    "method": "tasks/update",
                    "params": {
                        "id": task_id,
                        "status": "WORKING",
                        "thought": item["content"]
                    }
                }
            elif item["type"] == "text":
                evt = {
                    "jsonrpc": "2.0",
                    "method": "tasks/update",
                    "params": {
                        "id": task_id,
                        "status": "WORKING",
                        "output": {
                            "text": item["content"]
                        }
                    }
                }
            elif item["type"] == "a2ui":
                evt = {
                    "jsonrpc": "2.0",
                    "method": "tasks/update",
                    "params": {
                        "id": task_id,
                        "status": "WORKING",
                        "output": {
                            "a2ui": item["payload"]
                        }
                    }
                }
            else:
                continue

            yield json.dumps(evt) + "\n"

        # Final Completed Status
        final_update = {
            "jsonrpc": "2.0",
            "method": "tasks/update",
            "params": {
                "id": task_id,
                "status": "COMPLETED",
                "statusMessage": "GCP Architecture Recommendation complete."
            }
        }
        yield json.dumps(final_update) + "\n"
        self.tasks[task_id]["status"] = "COMPLETED"


# Helper alias for typing
Optional_str = str
