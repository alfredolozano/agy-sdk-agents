"""A2A Protocol Executor Bridge for GCP Architect Agent."""

import json
import uuid
import logging
from typing import Dict, Any, AsyncGenerator, Optional

from .agent import GcpArchitectAgent

logger = logging.getLogger("A2AExecutor")

class AgyAgentToA2AExecutor:
    """Bridge connecting A2A JSON-RPC requests to AGY GcpArchitectAgent execution."""

    def __init__(self, agent: GcpArchitectAgent):
        self.agent = agent
        self.tasks: Dict[str, Dict[str, Any]] = {}

    async def execute_task_stream(
        self, 
        task_id: Optional[str], 
        user_prompt: str,
        req_id: Optional[str] = None,
        req_method: str = "tasks/send"
    ) -> AsyncGenerator[str, None]:
        """Streams A2A formatted event chunks (NDJSON / SSE style) to caller."""
        if not task_id:
            task_id = str(uuid.uuid4())

        self.tasks[task_id] = {
            "id": task_id,
            "status": "WORKING",
            "prompt": user_prompt
        }

        is_message_stream = (req_method == "message/stream") or (req_id is not None and not task_id)

        # Yield Initial Task Created / Working Status
        if is_message_stream:
            init_evt = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "kind": "status-update",
                    "statusUpdate": {
                        "taskId": task_id,
                        "contextId": task_id,
                        "status": {
                            "state": "working"
                        }
                    }
                }
            }
        else:
            init_evt = {
                "jsonrpc": "2.0",
                "method": "tasks/update",
                "params": {
                    "id": task_id,
                    "status": "WORKING",
                    "statusMessage": "Agent initialized and analyzing request..."
                }
            }
        yield json.dumps(init_evt) + "\n"

        async for item in self.agent.process_turn(user_prompt):
            if item["type"] == "thought":
                if is_message_stream:
                    evt = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "kind": "message",
                            "message": {
                                "messageId": str(uuid.uuid4()),
                                "role": "agent",
                                "parts": [
                                    {
                                        "kind": "text",
                                        "text": item["content"]
                                    }
                                ]
                            }
                        }
                    }
                else:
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
                if is_message_stream:
                    evt = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "kind": "message",
                            "message": {
                                "messageId": str(uuid.uuid4()),
                                "role": "agent",
                                "parts": [
                                    {
                                        "kind": "text",
                                        "text": item["content"]
                                    }
                                ]
                            }
                        }
                    }
                else:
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
                if is_message_stream:
                    evt = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "kind": "message",
                            "message": {
                                "messageId": str(uuid.uuid4()),
                                "role": "agent",
                                "parts": [
                                    {
                                        "kind": "data",
                                        "data": item["payload"],
                                        "metadata": {
                                            "mimeType": "application/a2ui+json"
                                        }
                                    }
                                ]
                            }
                        }
                    }
                else:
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
        if is_message_stream:
            final_update = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "kind": "status-update",
                    "statusUpdate": {
                        "taskId": task_id,
                        "contextId": task_id,
                        "status": {
                            "state": "completed"
                        }
                    }
                }
            }
        else:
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
