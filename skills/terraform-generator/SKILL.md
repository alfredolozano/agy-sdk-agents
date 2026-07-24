---
name: terraform-generator
description: Expert skill for generating production-grade, modular Terraform (HCL) infrastructure stacks for GCP workloads.
---

# Terraform IaC Generator Skill

## Overview
This skill instructs the agent on generating production-ready, security-hardened HashiCorp Terraform (HCL) code for Google Cloud resources.

## Guidelines & Best Practices
1. **Always use modern HCL syntax** (Terraform >= 1.5.0, Google Provider >= 5.0).
2. **Enforce Private & Secure Defaults**:
   - Enable CMEK encryption (`kms_key_name`).
   - Disable public IP access on database instances and GKE nodes.
   - Configure Serverless VPC Access or Private Service Connect.
3. **Always output clean code blocks**: ` ```hcl `

## Example Terraform Structure
```hcl
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_cloud_run_v2_service" "app" {
  name     = "gcp-architect-service"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    containers {
      image = "gcr.io/${var.project_id}/app:latest"
      resources {
        limits = {
          cpu    = "2"
          memory = "4Gi"
        }
      }
    }
  }
}
```
