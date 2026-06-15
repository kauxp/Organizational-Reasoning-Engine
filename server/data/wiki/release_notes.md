# Release Notes — auth-service

This document tracks the release history for auth-service. For the full release process, see deployment_guide.md.

---

## v2.4.0 — Planned (target: June 30, 2026)

**Highlights**
- OAuth 2.0 PKCE authorization endpoint (PROJ-112, commit c9d2e55f, author: Priya Nair)
- Required for Q3 mobile SSO milestone (PM-Q3-04, PROJ-150)
- Currently in security review — pending sign-off on PKCE verifier entropy requirements
- Mobile team (PROJ-144) blocked on this release for integration testing

---

## v2.3.1 — Released May 30, 2026 at 14:00 UTC (Hotfix)

**Hotfix for critical JWT regression. See PROJ-089.**

**Changes**
- `hotfix: restore correct JWT expiry — 24h not 10min` (commit b7c1e44, author: Liam Torres)
- Corrected `JWT_TTL_MS` constant in `config/auth_config.yaml` and `src/token_factory.py`

**Release Process**
- Hotfix branch from `main`, single reviewer (per deployment_guide.md hotfix policy)
- Staging smoke tests passed; production deployed 14:00 UTC
- Root cause: commit a3f2d91 introduced in v2.3.0 accidentally set TTL in seconds (10) instead of milliseconds (86400000). Tokens expired after 10 minutes rather than 24 hours.

**Impact of the v2.3.0 regression before this fix was deployed**
- Blocked the v2.3.1 planned release — see issue PROJ-089
- Payments-service saw ~12% 401 error rate for 28 minutes (PROJ-167) because it validates JWTs via auth-service on every request and expired tokens were rejected

---

## v2.3.0 — Released May 28, 2026 (Reverted to v2.3.1 hotfix path)

**Changes**
- Redis session storage migration complete (ADR-003, PROJ-060, commit d4e3f66)
- Refactored `token_factory.py` for cleaner TTL configuration — introduced regression (commit a3f2d91)

**Known Issues (discovered post-deploy)**
- PROJ-089: JWT TTL constant set to seconds instead of milliseconds
  - Tokens expiring after 10 minutes instead of 24 hours
  - Caused downstream 401 errors in payments-service (PROJ-167)
  - Fixed in v2.3.1

---

## v2.2.0 — Released April 10, 2026

**Changes**
- OpenTelemetry tracing instrumentation (ADR-004, PROJ-130, commit 30e9f226)
- Allows end-to-end latency attribution across auth → payments → notification flows

---

## v2.1.0 — Released March 5, 2026

**Changes**
- Rate limiting enforced at API gateway layer (PROJ-072, commit 29d8e115)
- auth-service updated to emit rate-limit headers for downstream consumption

---

## v1.x — Legacy (pre-microservices)

auth-service was extracted from the monolith in Q1 2024 (PROJ-055, ADR-001, commit 41f0a337). All releases prior to v2.0.0 refer to the monolith era.

---

# Release Notes — payments-service

## v3.2.1 — Released May 31, 2026

**Changes**
- Defensive token refresh retry on 401 responses from auth-service (PROJ-167, commit f6a7b8c9, author: Sarah Chen)
- Prevents cascading 401 errors if auth-service has a transient JWT issue (e.g., PROJ-089 recurrence)

## v3.2.0 — Released May 28, 2026

**Changes**
- `discount_code` column added to orders table via migration 0041 (PROJ-101)
- BUG: Migration script dropped composite index `(user_id, created_at)` on orders table
- Caused checkout latency spike from 8ms → 1.4s on May 28 (PROJ-101)
- Index restored manually by Ravi Mehta at 10:22 UTC; migration corrected in PR #341

---

# Release Notes — notification-service

## v1.8.1 — Released June 2, 2026

**Changes**
- Fixed Redis connection pool exhaustion (PROJ-122, commit e5f4a77, author: James Okonkwo)
- Connections are now returned to the pool on all error paths in `notification_sender.py`
- Incident post-mortem: INC-2026-006

## v1.8.0 — Released June 1, 2026 (do not use — OOM regression)

**Changes**
- Changed Redis connection pooling strategy (PR #312) — introduced OOM regression under load
- Memory leak: connections not returned to pool on error path
- See INC-2026-006 for incident timeline; rolled back to v1.7.2, then forward to v1.8.1
