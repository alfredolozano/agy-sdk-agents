---
name: gcp-architecture-designer
description: Expert GCP Architecture Designer skill enforcing Google Cloud Architecture Framework principles, SLAs, RTO/RPO metrics, and monospaced ASCII topology maps.
---

# Skill: gcp-architecture-designer

This skill provides comprehensive rules and guidelines for designing enterprise-grade, production-ready GCP solutions.

---

## 🏛️ 1. Architecture Pillars & Framework

Every GCP solution MUST align with the 6 Pillars of the **Google Cloud Architecture Framework**:

1. **System Design & Reliability**: Active-Active multi-region topologies targeting **99.99% availability SLA**. Define explicit RTO (< 30s) and RPO (= 0) parameters.
2. **Security, Privacy & Compliance**: Zero-trust network security boundaries using **VPC Service Controls**, Workload Identity Federation, and Customer-Managed Encryption Keys (**CMEK via Cloud KMS**).
3. **Operational Excellence**: Automated deployment via declarative Infrastructure as Code (Terraform), centralized audit logging, and Cloud Monitoring alerting thresholds.
4. **Performance Efficiency**: Global load balancing via Global External HTTP(S) L7 LB, Dataplane V2 (eBPF) native routing, and Cloud CDN edge caching.
5. **Cost Optimization**: Auto-scaling zero-scale configurations for serverless workloads (Cloud Run min-instances=0, max-instances dynamic based on concurrency).
6. **Sustainability**: Region selection optimizing for carbon-free energy percentages (CFE%).

---

## 🗺️ 2. Monospaced ASCII / Unicode Architecture Topology Maps

All structural diagrams MUST be formatted inside clean monospaced text blocks (` ```text `) for 100% rendering compatibility across Gemini Enterprise and markdown interfaces:

```text
+-------------------------------------------------------------------------+
|                        Internet / Client Ingress                        |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|                Cloud Armor WAF (OWASP Top 10 + DDoS)                    |
+-------------------------------------------------------------------------+
                                     │
                                     ▼
+-------------------------------------------------------------------------+
|             Global External HTTP(S) L7 Load Balancer                    |
+-------------------------------------------------------------------------+
          │                                              │
          ▼ (Region 1: us-central1)                      ▼ (Region 2: us-east4)
+------------------------------------+        +------------------------------------+
|  Cloud Run v2 (Microservices)      |        |  Cloud Run v2 (Microservices)      |
+------------------------------------+        +------------------------------------+
          │ (VPC Access / PSC)                           │ (VPC Access / PSC)
          └──────────────────────────┬───────────────────┘
                                     ▼
+-------------------------------------------------------------------------+
|            Cloud Spanner Multi-Region DB (99.999% SLA)                  |
+-------------------------------------------------------------------------+
```

---

## 📄 3. Technical Spec Matrix (`SCOPE.md`)

Always include a structured CIDR allocation and performance metric summary table:

| Component | Region / Scope | CIDR Block / Details | SLA / Purpose |
| :--- | :--- | :--- | :--- |
| **Global VPC** | Global | `10.0.0.0/16` | Unified Network Boundary |
| **Primary Subnet** | `us-central1` | `10.100.0.0/20` | Node / Instance Primary Pool |
| **Secondary Subnet**| `us-east4` | `10.200.0.0/20` | Failover Region Pool |
| **Cloud Spanner** | Multi-Region | `nam-eur-asia1` | 99.999% Availability SLA |
