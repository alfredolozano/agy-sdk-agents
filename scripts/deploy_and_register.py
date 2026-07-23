#!/usr/bin/env python3
"""Automation script to deploy GCP Architect Agent to Cloud Run & register with Gemini Enterprise."""

import os
import sys
import json
import subprocess
import requests

PROJECT_ID = "agentspace-sandbox-465220"
GE_APP_ID = "ge-test-instance_1763486892988"
SERVICE_NAME = "gcp-architect-agent"
REGION = "us-central1"


def run_cmd(cmd, check=True):
    print(f"--> Executing: {cmd}")
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"ERROR executing command:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        sys.exit(res.returncode)
    return res.stdout.strip()


def main():
    print(f"=== Deploying {SERVICE_NAME} to GCP Project: {PROJECT_ID} ===")

    # Step 1: Deploy to Cloud Run
    deploy_cmd = (
        f"gcloud run deploy {SERVICE_NAME} "
        f"--source . "
        f"--project={PROJECT_ID} "
        f"--region={REGION} "
        f"--allow-unauthenticated "
        f"--set-env-vars=GCP_PROJECT={PROJECT_ID} "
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

    # Step 4: Register Agent with Gemini Enterprise
    print(f"=== Registering A2A Agent with Gemini Enterprise App: {GE_APP_ID} ===")
    
    # Get gcloud access token
    token = run_cmd("gcloud auth print-access-token")
    
    reg_url = (
        f"https://discoveryengine.googleapis.com/v1alpha/"
        f"projects/{PROJECT_ID}/locations/global/collections/default_collection/"
        f"engines/{GE_APP_ID}/a2aAgents"
    )
    
    headers = {
        "Authorization": f"Bearer {token}",
        "x-goog-user-project": PROJECT_ID,
        "Content-Type": "application/json"
    }
    
    payload = {
        "displayName": agent_card["name"],
        "agentCard": agent_card
    }
    
    print(f"--> Sending registration request to Discovery Engine...")
    reg_resp = requests.post(reg_url, headers=headers, json=payload)
    
    print(f"Registration HTTP Status: {reg_resp.status_code}")
    print(f"Response Body: {reg_resp.text}")
    
    if reg_resp.status_code in [200, 201]:
        print("🎉 SUCCESS! GCP Solutions Architect Agent successfully registered with Gemini Enterprise App!")
    else:
        print(f"⚠️ Registration API returned {reg_resp.status_code}. Checking alternative registration payload format...")
        # Try direct agent registration payload structure
        direct_payload = {
            "name": agent_card["name"],
            "description": agent_card["description"],
            "url": agent_card["url"],
            "iconUrl": agent_card["iconUrl"],
            "protocolVersion": agent_card["protocolVersion"],
            "capabilities": agent_card["capabilities"],
            "skills": agent_card["skills"]
        }
        alt_resp = requests.post(reg_url, headers=headers, json={"agentCardJson": json.dumps(direct_payload)})
        print(f"Alt Registration Status: {alt_resp.status_code}, Response: {alt_resp.text}")

if __name__ == "__main__":
    main()
