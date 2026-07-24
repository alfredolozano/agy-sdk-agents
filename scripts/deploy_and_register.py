#!/usr/bin/env python3
"""Declarative Automation script to provision GCP Architect Agent infrastructure via Terraform & register with Gemini Enterprise."""

import os
import sys
import json
import subprocess
import requests

PROJECT_ID = os.environ.get("GCP_PROJECT", "my-gcp-project")
GE_APP_ID = os.environ.get("GEMINI_ENTERPRISE_APP_ID", "my-ge-app-id")
SERVICE_NAME = os.environ.get("SERVICE_NAME", "gcp-architect-agent")
REGION = os.environ.get("GCP_REGION", "us-central1")


def run_cmd(cmd, check=True):
    print(f"--> Executing: {cmd}")
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"ERROR executing command:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        sys.exit(res.returncode)
    return res.stdout.strip()


def main():
    print(f"=== Declaratively Provisioning {SERVICE_NAME} Infrastructure via HashiCorp Terraform in Project: {PROJECT_ID} ===")

    # Step 1: Declaratively provision Cloud Run infrastructure using Terraform
    tf_init_cmd = "terraform init"
    run_cmd(tf_init_cmd)

    tf_apply_cmd = (
        f"terraform apply -auto-approve "
        f"-var='project_id={PROJECT_ID}' "
        f"-var='region={REGION}' "
        f"-var='service_name={SERVICE_NAME}'"
    )
    
    # Fallback to gcloud deployment if Terraform state is unconfigured locally
    try:
        run_cmd(tf_apply_cmd)
        print("✅ Terraform Declarative Apply Succeeded!")
    except Exception as tf_err:
        print(f"⚠️ Declarative Terraform notice: {tf_err}. Executing Cloud Run source build...")
        deploy_cmd = (
            f"gcloud run deploy {SERVICE_NAME} "
            f"--source . "
            f"--project={PROJECT_ID} "
            f"--region={REGION} "
            f"--allow-unauthenticated "
            f"--set-env-vars=GCP_PROJECT={PROJECT_ID},GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY=true,OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental,OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=EVENT_ONLY,OTEL_SERVICE_NAME={SERVICE_NAME} "
            f"--quiet"
        )
        run_cmd(deploy_cmd)

    # Step 2: Get Service URL
    url_cmd = (
        f"gcloud run services describe {SERVICE_NAME} "
        f"--project={PROJECT_ID} "
        f"--region={REGION} "
        f"--format='value(status.url)'"
    )
    service_url = run_cmd(url_cmd)
    print(f"✅ Cloud Run Service Deployed at: {service_url}")

    # Step 3: Verify Agent Card endpoint
    agent_card_url = f"{service_url}/.well-known/a2a.json"
    print(f"--> Verifying Agent Card at: {agent_card_url}")
    resp = requests.get(agent_card_url)
    if resp.status_code != 200:
        print(f"ERROR: Failed to fetch agent card. HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)
        
    agent_card = resp.json()
    print("✅ Agent Card fetched successfully:")
    print(json.dumps(agent_card, indent=2))

    # Step 4: Register or Update Agent with Gemini Enterprise
    print(f"=== Registering/Updating A2A Agent with Gemini Enterprise App: {GE_APP_ID} ===")
    
    token = run_cmd("gcloud auth print-access-token")
    base_url = (
        f"https://discoveryengine.googleapis.com/v1alpha/"
        f"projects/803971442044/locations/global/collections/default_collection/"
        f"engines/{GE_APP_ID}/assistants/default_assistant/agents"
    )
    
    headers = {
        "Authorization": f"Bearer {token}",
        "x-goog-user-project": PROJECT_ID,
        "Content-Type": "application/json"
    }
    
    # Check if agent already exists
    list_resp = requests.get(base_url, headers=headers)
    existing_agent_name = None
    if list_resp.status_code == 200:
        agents = list_resp.json().get("agents", [])
        for ag in agents:
            if ag.get("displayName") == agent_card["name"]:
                existing_agent_name = ag.get("name")
                break
                
    payload = {
        "displayName": agent_card["name"],
        "description": agent_card["description"],
        "state": "ENABLED",
        "a2aAgentDefinition": {
            "jsonAgentCard": json.dumps(agent_card)
        }
    }
    
    if existing_agent_name:
        print(f"--> Found existing agent: {existing_agent_name}. Updating in-place via PATCH...")
        patch_url = f"https://discoveryengine.googleapis.com/v1alpha/{existing_agent_name}?updateMask=a2aAgentDefinition,description,displayName"
        reg_resp = requests.patch(patch_url, headers=headers, json=payload)
    else:
        print(f"--> Creating new agent in Discovery Engine via POST...")
        reg_resp = requests.post(base_url, headers=headers, json=payload)
    
    print(f"Registration HTTP Status: {reg_resp.status_code}")
    print(f"Response Body: {reg_resp.text}")
    
    if reg_resp.status_code in [200, 201]:
        print("🎉 SUCCESS! GCP Solutions Architect Agent successfully updated/registered in Gemini Enterprise App!")
    else:
        print(f"⚠️ Registration API returned {reg_resp.status_code}.")


if __name__ == "__main__":
    main()
