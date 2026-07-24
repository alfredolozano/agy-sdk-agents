variable "project_id" {
  type        = string
  description = "The GCP Project ID where the agent service and resources will be deployed."
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "The GCP region for Cloud Run deployment."
}

variable "service_name" {
  type        = string
  default     = "gcp-architect-agent"
  description = "The Cloud Run service name."
}
