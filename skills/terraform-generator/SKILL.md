---
name: terraform-generator
description: Expert Terraform IaC Generator skill producing production-ready, security-hardened HashiCorp Terraform HCL code modules for Google Cloud Platform.
---

# Skill: terraform-generator

This skill defines the strict code generation standards for HashiCorp Terraform modules on GCP.

---

## 🛠️ 1. Code Generation Rules

1. **Provider Version Pinning**: Always pin `required_version >= 1.5.0` and `hashicorp/google ~> 5.0`.
2. **Identity & Least Privilege**: Map Google Service Accounts directly via Workload Identity. Exclude service account keys.
3. **Encryption at Rest**: Enforce Customer-Managed Encryption Keys (`database_encryption`, `encryption_key`) pointing to Cloud KMS crypto keys.
4. **Network Hardening**: Disable public IP assignments for databases (`enable_private_nodes = true`, `private_ip_google_access = true`).
5. **Clean Monospaced Formatting**: Output complete ready-to-apply HCL inside a ` ```hcl ` block.

---

## 📦 2. Production Terraform Module Reference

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

# Cloud KMS Crypto Key for CMEK Encryption
resource "google_kms_key_ring" "keyring" {
  name     = "${var.service_name}-keyring"
  location = var.region
}

resource "google_kms_crypto_key" "cmek_key" {
  name            = "${var.service_name}-cmek"
  key_ring        = google_kms_key_ring.keyring.id
  rotation_period = "7776000s" # 90 Days Rotation
}

# Serverless Cloud Run v2 Service
resource "google_cloud_run_v2_service" "workload" {
  name     = var.service_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    scaling {
      min_instance_count = 1
      max_instance_count = 10
    }

    containers {
      image = "gcr.io/${var.project_id}/${var.service_name}:latest"

      resources {
        limits = {
          cpu    = "2000m"
          memory = "4Gi"
        }
      }
    }
  }
}

output "service_url" {
  value       = google_cloud_run_v2_service.workload.uri
  description = "Deployed Cloud Run internal service endpoint"
}
```
