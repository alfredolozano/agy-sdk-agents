#!/usr/bin/env python3
"""Automated Golden Evaluation Suite for measuring AGY Agent quality and regressions."""

import os
import sys
import json
import asyncio
import logging

from gcp_architect_agent.agent import GcpArchitectAgent

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("AgentEvalSuite")

async def run_evals():
    dataset_path = os.path.join(os.path.dirname(__file__), "golden_dataset.json")
    if not os.path.exists(dataset_path):
        logger.error(f"Golden dataset not found at {dataset_path}")
        sys.exit(1)

    with open(dataset_path, "r") as f:
        eval_cases = json.load(f)

    agent = GcpArchitectAgent()
    passed = 0
    total = len(eval_cases)

    print(f"\n🧪 Starting Automated Golden Evaluation Suite ({total} cases)...\n" + "=" * 60)

    for case in eval_cases:
        eval_id = case["id"]
        prompt = case["prompt"]
        expected_keywords = case["expected_keywords"]
        required_sections = case["required_sections"]

        print(f"--> Running Eval Case [{eval_id}]: '{prompt[:45]}...'")

        full_response = ""
        async for turn in agent.process_turn(prompt, session_id=f"eval_{eval_id}"):
            if turn["type"] == "text":
                full_response += turn["content"]

        # Assertions
        missing_keywords = [kw for kw in expected_keywords if kw.lower() not in full_response.lower()]
        missing_sections = [sec for sec in required_sections if sec.lower() not in full_response.lower()]

        if not missing_keywords and not missing_sections:
            passed += 1
            print(f"  ✅ [{eval_id}] PASSED (Keywords & Sections Verified)")
        else:
            print(f"  ❌ [{eval_id}] FAILED")
            if missing_keywords:
                print(f"     Missing Keywords: {missing_keywords}")
            if missing_sections:
                print(f"     Missing Sections: {missing_sections}")

    print("=" * 60)
    accuracy = (passed / total) * 100
    print(f"📊 EVALUATION SUMMARY: {passed}/{total} Passed ({accuracy:.1f}% Accuracy)\n")

    if accuracy < 100.0:
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run_evals())
