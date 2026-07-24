---
name: a2ui-builder
description: Generates v0.9 A2UI JSON Lines (JSONL) payloads for rich interactive UI rendering in Gemini Enterprise.
---

# Skill: a2ui-builder (v0.9 Specification)

This skill defines the rules, message ordering, catalog selection, and JSON Lines (JSONL) formatting for rendering rich interactive A2UI components.

---

## 📜 1. Message Ordering & Protocol Rules

Every A2UI v0.9 payload consists of continuous single-line JSON objects (JSON Lines) wrapped in a ` ```a2ui ` markdown code block. Every message object MUST include `"version": "v0.9"`.

### Strict Message Sequence:
1. **`createSurface`**: Signals client to create a surface. Defines `surfaceId` and `catalogId`.
2. **`updateComponents`**: Defines the component tree. Must include a component with `id: "root"`.
3. **`updateDataModel`**: Defines the data model values that components bind to via JSON Pointers (`/path`).

---

## 🎨 2. Catalog Selection

Use the **Material Catalog v0.9**:
`catalogId`: `"https://a2ui.org/specification/v0_9/material_catalog.json"`

### Core Material Components:
- **Layout**: `MaterialCard`, `MaterialColumn`, `MaterialRow`, `MaterialGridList`
- **Text & Badges**: `MaterialText` (styles: `headline1`, `headline2`, `body1`, `caption`), `MaterialBadge`
- **Actions**: `MaterialButton` (variants: `filled`, `outlined`, `text`), `MaterialIconButton`
- **Data Presentation**: `MaterialTable`, `MaterialTabs`, `MaterialProgressIndicator`
- **Form Controls**: `MaterialSelect`, `MaterialDatepicker`, `MaterialSlider`, `MaterialSlideToggle`

---

## 🔗 3. Data Binding & JSON Pointers

Every dynamic component property value MUST reference an element in the data model using valid JSON Pointer syntax starting with `/`.

### Example Data Binding:
```json
{"id": "title", "component": "MaterialText", "text": {"path": "/app/title"}}
```

---

## 💡 4. Complete Validated A2UI Payload Template

When generating an A2UI component payload for GCP Architecture options, output the following structured JSONL payload inside a ` ```a2ui ` code block:

```a2ui
{"version": "v0.9", "createSurface": {"surfaceId": "gcp_architecture_surface", "catalogId": "https://a2ui.org/specification/v0_9/material_catalog.json"}}
{"version": "v0.9", "updateComponents": {"surfaceId": "gcp_architecture_surface", "components": [{"id": "root", "component": "MaterialColumn", "children": ["header_card", "action_row"]}, {"id": "header_card", "component": "MaterialCard", "children": ["card_title", "card_desc"]}, {"id": "card_title", "component": "MaterialText", "text": {"path": "/architecture/title"}, "style": "headline2"}, {"id": "card_desc", "component": "MaterialText", "text": {"path": "/architecture/summary"}, "style": "body1"}, {"id": "action_row", "component": "MaterialRow", "children": ["btn_deploy", "btn_spec", "btn_audit"]}, {"id": "btn_deploy", "component": "MaterialButton", "label": {"path": "/actions/deploy_label"}, "variant": "filled", "action": {"event": {"name": "deploy_tf", "context": {"actionId": "deploy_tf"}}}}, {"id": "btn_spec", "component": "MaterialButton", "label": {"path": "/actions/spec_label"}, "variant": "outlined", "action": {"event": {"name": "view_spec", "context": {"actionId": "view_spec"}}}}, {"id": "btn_audit", "component": "MaterialButton", "label": {"path": "/actions/audit_label"}, "variant": "text", "action": {"event": {"name": "run_audit", "context": {"actionId": "run_audit"}}}}]}}
{"version": "v0.9", "updateDataModel": {"surfaceId": "gcp_architecture_surface", "path": "/architecture", "value": {"title": "🏛️ GCP Multi-Region Production Blueprint", "summary": "Active-Active dual-region Cloud Run v2 with Cloud Spanner, Cloud Armor WAF, and VPC Service Controls."}}}
{"version": "v0.9", "updateDataModel": {"surfaceId": "gcp_architecture_surface", "path": "/actions", "value": {"deploy_label": "⚡ Deploy Terraform", "spec_label": "📄 View Technical Spec", "audit_label": "🔒 Security Audit"}}}
```
