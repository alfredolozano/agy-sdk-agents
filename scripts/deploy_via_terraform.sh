#!/usr/bin/env bash
# Declarative Terraform Deployment Script for AGY Architect Agent
set -e

PROJECT_ID="${GCP_PROJECT:-my-gcp-project}"
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-gcp-architect-agent}"

echo "=== Declarative Terraform Deployment: ${SERVICE_NAME} ==="

terraform init
terraform plan -var="project_id=${PROJECT_ID}" -var="region=${REGION}" -var="service_name=${SERVICE_NAME}"
terraform apply -auto-approve -var="project_id=${PROJECT_ID}" -var="region=${REGION}" -var="service_name=${SERVICE_NAME}"

echo "✅ Declarative Terraform IaC Deployment Complete!"
