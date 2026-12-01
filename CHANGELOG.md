# Changelog

## 2026-11-25 — initial hardening and audit

- Added `docs/AUDIT.md` and a phased plan for prompt backlog items 1–15 and sections 6–10.
- Added conservative assumptions in `docs/DECISIONS.md` to preserve the existing DB and avoid inventing research data.
- Added staff password session gate, CSRF checks for mutating API requests, basic security headers, configurable bind address, and an explicit staff-only pilot-readiness page (backlog 12–14, gates section 9). This is an initial boundary, not a complete pilot-ready auth system.
- Changed participant DELETE endpoint to withdrawal timestamp update (backlog 4).
- Corrected launcher port text (backlog 7).
- Added first-pass architecture, API, data dictionary, teacher guide, facilitator runbook, privacy, readiness, and traceability documentation (sections 8–9).

Remaining work: schema migrations/rubric, validated role permissions, identity-key separation, full soft-delete audit, curriculum authoring, research capture/reports, learner modules/tools, packaging, backup/restore, offline install, and automated validation.
