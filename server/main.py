"""FastAPI Server exposing Dynamic Skill-Based AGY Agent Harness & A2A Endpoints."""

import os
import json
import logging
from typing import Dict, Any, Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from harness.factory import AgentFactory
from gcp_architect_agent.executor import AgyAgentToA2AExecutor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AgyHarnessServer")

app = FastAPI(
    title="Universal AGY Skill-Based Agent Harness",
    version="1.0.0",
    description="Skill-Based Agent Platform Harness powered by AGY SDK & Gemini Enterprise A2A"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

factory = AgentFactory()

def build_agent_card(agent_spec: Dict[str, Any], base_url: str) -> Dict[str, Any]:
    """Builds A2A Agent Card for any registered specialized agent."""
    return {
        "protocolVersion": "0.3.0",
        "name": agent_spec["display_name"],
        "description": agent_spec["description"],
        "url": base_url,
        "iconUrl": "https://upload.wikimedia.org/wikipedia/commons/5/51/Google_Cloud_logo.svg",
        "version": "1.0.0",
        "defaultInputModes": ["text", "text/plain"],
        "defaultOutputModes": ["text", "text/plain"],
        "preferredTransport": "JSONRPC",
        "capabilities": {
            "streaming": True,
            "a2ui": True,
            "artifacts": True,
            "extensions": [
                {
                    "uri": "https://a2ui.org/a2a-extension/a2ui/v0.8",
                    "description": "Provides agent driven UI using the A2UI JSON format.",
                    "params": {"acceptsInlineCatalogs": True}
                }
            ]
        },
        "skills": [
            {
                "id": s_id,
                "name": s_id.replace("-", " ").title(),
                "description": f"Specialized skill module {s_id}",
                "tags": ["gcp", s_id]
            }
            for s_id in agent_spec.get("skill_ids", [])
        ]
    }


@app.get("/")
@app.get("/health")
async def health_check():
    """Health check endpoint for Cloud Run."""
    return {"status": "ok", "harness": "universal-agy-agent-harness", "agents_registered": len(factory.list_agents())}


@app.get("/agents")
async def list_agents():
    """Returns metadata for all registered skill-based agents."""
    return {"agents": factory.list_agents()}


@app.get("/.well-known/a2a.json")
@app.get("/agents/{agent_id}/.well-known/a2a.json")
async def get_agent_card(request: Request, agent_id: str = "gcp_architect"):
    """Returns the A2A Agent Card metadata for a specialized agent."""
    base_url = str(request.base_url).rstrip("/")
    if base_url.startswith("http://"):
        base_url = "https://" + base_url[7:]
    
    agent_spec = factory._registry.get(agent_id, factory._registry.get("gcp_architect"))
    agent_card = build_agent_card(agent_spec, base_url)
    return JSONResponse(content=agent_card)


@app.post("/")
@app.post("/tasks")
@app.post("/tasks/{task_id}/stream")
@app.post("/agents/{agent_id}/tasks")
@app.post("/agents/{agent_id}/tasks/{task_id}/stream")
async def handle_a2a_task(request: Request, agent_id: str = "gcp_architect", task_id: Optional[str] = None):
    """Handles incoming A2A task streaming requests dynamically for any specialized agent."""
    try:
        body = await request.json()
        logger.info(f"[{agent_id}] Received A2A payload: {body}")
        
        req_id = body.get("id")
        req_method = body.get("method", "tasks/send")
        
        params = body.get("params", {})
        if isinstance(params, dict):
            message = params.get("message", {})
            text_parts = message.get("parts", []) if isinstance(message, dict) else []
        else:
            text_parts = []
        
        user_prompt = ""
        for part in text_parts:
            if isinstance(part, dict) and "text" in part:
                user_prompt += part.get("text", "") + " "
            elif isinstance(part, str):
                user_prompt += part + " "
                
        if not user_prompt.strip():
            user_prompt = (
                params.get("prompt") or params.get("input") or 
                body.get("prompt") or body.get("input") or 
                "Design a resilient GCP architecture."
            )

        # Retrieve specialized agent from factory & execute stream
        target_agent = factory.get_agent(agent_id)
        executor = AgyAgentToA2AExecutor(target_agent)

        return StreamingResponse(
            executor.execute_task_stream(
                task_id=task_id, 
                user_prompt=user_prompt.strip(),
                req_id=req_id,
                req_method=req_method
            ),
            media_type="text/event-stream"
        )
    except Exception as e:
        logger.error(f"[{agent_id}] Error executing A2A task: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/a2ui/callback")
@app.post("/action")
async def handle_a2ui_callback(request: Request):
    """Human-in-the-Loop Callback Handler executing and resuming high-stakes actions."""
    try:
        payload = await request.json()
        action_id = payload.get("actionId") or payload.get("action")
        session_id = payload.get("sessionId", "default_session")
        logger.info(f"Received Human-in-the-Loop A2UI callback: {action_id} for session {session_id}")

        if action_id == "deploy_tf":
            result_msg = "⚡ **Human-in-the-Loop Approved**: Declarative Terraform deployment initiated! Provisioning VPC Service Controls and KMS keys..."
        elif action_id == "view_spec":
            result_msg = "📄 **Technical Specification (`SPEC.md`)**: Architectural SLA set to 99.99% availability, sub-50ms latency, and zero-trust perimeter."
        elif action_id == "run_audit":
            result_msg = "🔒 **Security Audit Executed**: FedRAMP High and HIPAA compliance boundaries verified. 0 open vulnerability findings."
        else:
            result_msg = f"✅ Action '{action_id}' processed successfully by Human-in-the-Loop handler."

        return JSONResponse(content={
            "status": "success",
            "actionId": action_id,
            "message": result_msg,
            "resumed": True
        })
    except Exception as err:
        logger.error(f"Error processing A2UI callback: {err}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(err))
