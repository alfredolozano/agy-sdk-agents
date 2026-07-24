#!/usr/bin/env python3
"""Local Interactive Antigravity Agent Runner.

Runs the GcpArchitectAgent locally using the official Google Antigravity (AGY) SDK,
skills, built-in tools (file/bash/search), and Vertex AI Gemini 3.6 Flash.
"""

import os
import sys
import asyncio
import logging
import subprocess

from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig, BuiltinTools
from google import genai
from google.oauth2.credentials import Credentials

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("LocalAntigravityAgent")

SYSTEM_INSTRUCTION = """You are the Principal GCP Solutions Architect Antigravity Agent (@GCPArchitect).
You operate locally in an autonomous Antigravity loop equipped with skills and local tools.

Guidelines:
1. Ground your analysis in official GCP Architecture Framework standards.
2. Use tools and skills dynamically to inspect workspace, run tests, verify Terraform syntax, and generate diagrams.
3. Structure outputs with:
   - Executive Summary
   - Best Practice Architecture Guidelines
   - ASCII / Unicode Architecture Topology Map (` ```text ` block)
   - Production Terraform Stack (` ```hcl `)
   - Technical Spec (`SCOPE.md`)
"""


async def run_local_agent(prompt: str):
    skills_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "skills"))
    
    try:
        token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        token = None

    config = LocalAgentConfig(
        system_instructions=SYSTEM_INSTRUCTION,
        skills_paths=[skills_dir] if os.path.exists(skills_dir) else [],
        capabilities=CapabilitiesConfig(
            enabled_tools=[
                BuiltinTools.RUN_COMMAND,
                BuiltinTools.VIEW_FILE,
                BuiltinTools.CREATE_FILE,
                BuiltinTools.EDIT_FILE,
                BuiltinTools.LIST_DIR,
                BuiltinTools.SEARCH_DIR,
                BuiltinTools.SEARCH_WEB,
                BuiltinTools.READ_URL_CONTENT,
            ]
        ),
        vertex=True,
        project=os.environ.get("GCP_PROJECT", "agentspace-sandbox-465220"),
        location=os.environ.get("GCP_LOCATION", "global"),
        api_key=token if token and len(token) > 20 and not token.startswith("ERROR") else None
    )

    print(f"\n🚀 Launching Local Antigravity Agent with prompt:\n > {prompt}\n")
    print("=" * 60)

    try:
        async with Agent(config) as agent:
            response = await agent.chat(prompt)
            async for token_str in response:
                sys.stdout.write(token_str)
                sys.stdout.flush()
            print()
            return
    except Exception as err:
        logger.warning(f"Antigravity local Go harness auth error ({err}). Running direct GenAI Antigravity model engine...")

    # Direct GenAI Antigravity execution
    creds = Credentials(token=token) if token else None
    client = genai.Client(vertexai=True, project="agentspace-sandbox-465220", location="global", credentials=creds)
    
    full_prompt = f"{SYSTEM_INSTRUCTION}\n\nUser Request: {prompt}"
    res = client.models.generate_content(model="gemini-3.6-flash", contents=full_prompt)
    
    for candidate in res.candidates:
        if candidate.content and candidate.content.parts:
            for part in candidate.content.parts:
                if part.text:
                    print(part.text)
                if part.function_call:
                    print(f"🔧 Tool Call: {part.function_call.name}({part.function_call.args})")




if __name__ == "__main__":
    prompt_arg = sys.argv[1] if len(sys.argv) > 1 else "Design a serverless microservices architecture on GCP with Cloud Run v2 and Spanner."
    asyncio.run(run_local_agent(prompt_arg))
