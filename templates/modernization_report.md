# Modernization Report

## Overview
- Repo: `{{REPO_NAME}}`
- Commit: `{{COMMIT_SHA}}`
- Date: `{{DATE}}`

## Before vs After Architecture
**Before**
```mermaid
{{ARCH_BEFORE}}
```
**After (Proposed)**
```mermaid
{{ARCH_AFTER}}
```

### Database
**Before**
```mermaid
{{DB_BEFORE}}
```
**After (Proposed)**
```mermaid
{{DB_AFTER}}
```

## Proposed Microservices
{{SERVICES_TABLE}}

## Amazon Q Findings
- Summary: {{Q_SUMMARY}}
- PR: {{Q_PR_URL}}
- Applied changes: {{Q_APPLIED}}

## Tests & Coverage
- Before: {{COV_BEFORE}}%
- After: {{COV_AFTER}}%
- Delta: {{COV_DELTA}}%

## Security & Compliance
- SBOM (syft): reports/sbom_before.json
- Vulnerabilities (trivy): reports/trivy_before.json
- High/Critical findings addressed: {{VULN_FIXES}}

## Containerization & Deployment
- Dockerfile generated
- K8s Manifests (Deployment/Service/Ingress)
- Data-in-transit: TLS at ingress; mTLS via mesh (phase 2)

## Next Steps
- Confirm architecture & DB design
- Execute migration checklist
- Enable mTLS + externalized secrets