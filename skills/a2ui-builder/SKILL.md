---
name: a2ui-builder
description: Skill for constructing rich interactive A2UI JSON payload widgets (cards, specs, action buttons) for Gemini Enterprise chat interfaces.
---

# A2UI Builder Skill

## Overview
This skill governs the creation of Agent-to-UI (A2UI v0.8) JSON payloads to render rich interactive graphical components directly in Gemini Enterprise.

## Structure
Every A2UI payload emitted must be a valid JSON object matching the standard A2UI specification:
```json
{
  "a2ui": {
    "version": "0.8",
    "card": {
      "title": "🏛️ Architecture Blueprint",
      "summary": "Technical Spec & Terraform Stack",
      "buttons": [
        {"id": "spec", "label": "📄 View Technical Spec", "type": "primary"},
        {"id": "deploy", "label": "⚡ Deploy Terraform", "type": "secondary"}
      ]
    }
  }
}
```
