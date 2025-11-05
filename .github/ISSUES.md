# Sprint Issues for Hackathon Demo

## 1. Wire n8n environment & secrets
**Description:** Configure env vars: `LEGACY_REPO_URL`, `LEGACY_BRANCH`, `WORKDIR`, `STACK=java`, `SERVICE_NAME`.
**Checklist**
- [ ] n8n instance running (docker or local)
- [ ] Set env vars in n8n credentials
- [ ] Test “Run Modernization” trigger executes
**Tools:** n8n
**Testing:** Run workflow until Clone step succeeds
**Acceptance:** Repo cloned into WORKDIR/legacy

---

## 2. Java analysis pipeline
**Description:** Implement dependency, endpoint, and DB usage extraction for Java repo.
**Checklist**
- [ ] `scripts/analyze_java.sh` runs without error
- [ ] Outputs: `deps.txt`, `analysis/controllers.txt`, `analysis/routes.txt`, `analysis/db_uses.txt`
**Tools:** mvn, ripgrep
**Testing:** Check files populated
**Acceptance:** Files generated with non-empty content

---

## 3. Mermaid "Before" diagrams
**Description:** Auto-generate `docs/architecture_before.mmd` & `docs/db_before.mmd`.
**Checklist**
- [x] `gen_mermaid_arch.py` detects controllers/routes
- [x] `gen_mermaid_er.py` parses `schema.sql`
**Tools:** Python3
**Testing:** Open Mermaid preview; valid syntax
**Acceptance:** Diagrams render in Mermaid previewer
**Status:** ✅ IN PROGRESS - Already in enhanced workflow

---

## 4. Baseline tests + coverage (before)
**Description:** Run tests & collect coverage (before Amazon Q).
**Checklist**
- [ ] Maven tests run
- [ ] Copy JaCoCo to `reports/coverage/before/`
**Tools:** mvn, jacoco
**Testing:** View HTML report
**Acceptance:** Coverage % artifacts present

---

## 5. Amazon Q pass
**Description:** Run Amazon Q code review/modernization and open PR.
**Checklist**
- [ ] Q recommendations captured in PR
- [ ] Summary pasted into report draft
**Tools:** Amazon Q (IDE or API)
**Testing:** PR visible with code fixes
**Acceptance:** Link added to report

---

## 6. Coverage (after) + delta
**Description:** Re-run tests after Q changes; compute delta.
**Checklist**
- [ ] Copy JaCoCo to `reports/coverage/after/`
- [ ] `coverage_delta.py` outputs JSON with delta
**Tools:** mvn, python3
**Testing:** Ensure delta > 0
**Acceptance:** `coverage_delta.json` exists with correct numbers

---

## 7. SBOM + Vulnerabilities
**Description:** Generate SBOM and vuln scans.
**Checklist**
- [ ] `syft` JSON SBOM
- [ ] `trivy` JSON report
**Tools:** syft, trivy
**Testing:** Files present, parseable
**Acceptance:** Reports committed to `reports/`

---

## 8. Containerization
**Description:** Draft Dockerfile from template.
**Checklist**
- [x] Replace `{{SERVICE_NAME}}`
- [x] Build image locally
**Tools:** Docker
**Testing:** `docker build .` succeeds
**Acceptance:** Image runs and responds on 8080
**Status:** ✅ IN PROGRESS - Enhanced to generate per-service Dockerfiles

---

## 9. K8s manifests
**Description:** Generate Deployment/Service/Ingress.
**Checklist**
- [x] Replace `{{SERVICE_NAME}}`
- [x] Validate `kubectl apply --dry-run=client -f k8s/*.yaml`
**Tools:** kubectl
**Testing:** Dry-run OK
**Acceptance:** Manifests committed
**Status:** ✅ IN PROGRESS - Enhanced to generate per-service K8s manifests

---

## 10. Modernization Report
**Description:** Fill `templates/modernization_report.md` with real values.
**Checklist**
- [ ] Embed Mermaid diagrams
- [ ] Insert coverage numbers and PR link
- [ ] Add TLS/mTLS plan
**Tools:** Markdown
**Testing:** Render preview
**Acceptance:** Final report ready for judges

---

## 11. Revert/Tag discipline
**Description:** Tag key states and enable quick rollback.
**Checklist**
- [ ] `v0-before`, `v1-post-q`, `v2-containerized`
- [ ] Document revert steps in README
**Tools:** git
**Testing:** Check out tags locally
**Acceptance:** Reverts reproducible in <2 min

---

## 12. Demo script (runbook)
**Description:** Script the 5–7 min demo path.
**Checklist**
- [ ] n8n → steps visible
- [ ] Show diagrams, PR, coverage delta, SBOM
- [ ] Open report, close strong
**Tools:** Slides/Gamma + terminal
**Testing:** Dry-run 2x
**Acceptance:** Team aligned on flow

---

## 13. Service Boundary Proposal
**Description:** Add `scripts/propose_boundaries.py` to analyze Java code and propose microservice boundaries.
**Checklist**
- [x] Parse Java packages and classes
- [x] Identify service boundaries based on package structure
- [x] Output `reports/boundaries.json` with services array
**Tools:** Python3, AST parsing
**Testing:** Run on sample Java project
**Acceptance:** JSON contains logical service divisions
**Status:** ✅ IN PROGRESS - Fully implemented in enhanced workflow

---

## 14. Interactive Review UI (Mermaid + Plan)
**Description:** Add `ui/preview_server.py` to preview and edit architecture/ER Mermaid and migration plan. Include Approve/Cancel; POST to n8n webhook with shared secret.
**Checklist**
- [x] Mermaid + Markdown render in browser
- [x] Approve posts `decision=approve`
- [x] Cancel can submit edited `arch_mmd`, `er_mmd`, `plan_md` OR a `change_prompt`
**Tools:** Python3, Flask/FastAPI, HTML, Mermaid.js
**Testing:** Open `http://localhost:7654` and complete an approve and a cancel flow
**Acceptance:** Webhook receives expected payload and pipeline proceeds
**Status:** ✅ IN PROGRESS - Fully implemented

---

## 15. Webhook & Security
**Description:** Add n8n Webhook `/design/review` and validate `X-Modernizer-Secret` header.
**Checklist**
- [x] Secret injected via env
- [x] Reject requests without correct secret
**Tools:** n8n
**Testing:** Curl with/without header
**Acceptance:** Only authorized calls pass
**Status:** ✅ IN PROGRESS - Implemented in workflow

---

## 16. Apply Change Request Script
**Description:** Implement `scripts/apply_change_request.py` with safe patterns.
**Checklist**
- [x] Support rename/add/remove/connect primitives
- [x] Log changes to `reports/change_request.log`
**Tools:** Python3
**Testing:** Provide sample `reports/change_request.txt` and verify output files
**Acceptance:** Diagrams and plan updated deterministically
**Status:** ✅ IN PROGRESS - Fully implemented and tested

---

## 17. Diagram Re-render & Loop
**Description:** After Cancel edits or change request, regenerate diagrams and re-open UI until Approve.
**Checklist**
- [x] Pipeline loops until Approve
- [x] Files on disk are the single source of truth
**Tools:** n8n
**Testing:** Two cancel-revise iterations followed by approve
**Acceptance:** Final files reflect last approved state
**Status:** ✅ IN PROGRESS - Workflow logic implemented

---

## 18. Fallback to Single-Service
**Description:** If no boundaries/overrides found and `SERVICE_NAMES` not provided, keep single-service path.
**Checklist**
- [x] IF/Else branch
- [x] Docs updated
**Tools:** n8n
**Testing:** Unset variables
**Acceptance:** Single Dockerfile/K8s still generated
**Status:** ✅ IN PROGRESS - Fallback logic in ResolveServices node
