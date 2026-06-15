# Service Catalog

This document is the authoritative source for runtime dependencies, SLA targets, tech stack, and current health status for every production service at Acme Corp.

---

## auth-service

- **Owner**: Liam Torres (liam.torres@acme.internal) — see also service_ownership.md
- **Team**: Identity Platform
- **Tech Stack**: Python 3.11, FastAPI, SQLAlchemy, Alembic
- **Runtime Dependencies**:
  - PostgreSQL 14 (auth_db) — primary data store for user accounts and credentials
  - Redis Cluster — session storage per ADR-003 (PROJ-060); sessions expire after 24h matching JWT TTL
- **Dependents (services that call auth-service)**:
  - payments-service — validates JWT on every request
  - notification-service — validates JWT for user-targeted notifications
  - api-gateway — routes all authenticated traffic through auth validation
- **SLA**: 99.95% uptime | P0 response: 5 min | PagerDuty: @auth-oncall
- **Key Config**: JWT TTL = 24 hours (config/auth_config.yaml). Changing this value requires updating Redis session TTL to match — see PROJ-089 for what happens when these diverge.
- **Known Issues**: Redis Cluster node r3 shows elevated disk I/O — planned replacement in PROJ-160 (July 2026 maintenance window).
- **Recent Incidents**: PROJ-089 (JWT TTL regression, May 29–30); cascaded to payments-service (PROJ-167).

---

## payments-service

- **Owner**: Sarah Chen (sarah.chen@acme.internal)
- **Team**: Payments Platform
- **Tech Stack**: Python 3.11, FastAPI, SQLAlchemy, Alembic
- **Runtime Dependencies**:
  - PostgreSQL 14 (payments_db) — orders, transactions, refunds tables
  - auth-service — JWT validation on every inbound request; if auth-service is degraded, payments returns 401s
- **Dependents**: api-gateway (public checkout and payment APIs)
- **SLA**: 99.99% uptime | P0 response: 2 min | PagerDuty: @payments-oncall
- **Planned Upgrades**: PostgreSQL 14 → 16 upgrade scheduled Q3 2026 (PROJ-098), requires 20-minute maintenance window.
- **Recent Incidents**: PROJ-167 (401 spike May 30, caused by upstream auth-service JWT regression in PROJ-089). Fixed without code change once auth hotfix (b7c1e44) deployed. Added defensive token refresh retry in commit f6a7b8c9.

---

## notification-service

- **Owner**: James Okonkwo (james.okonkwo@acme.internal)
- **Team**: Core Platform
- **Tech Stack**: Python 3.11, FastAPI, Celery workers, Redis Cluster (queue), PostgreSQL 14 (notif_db)
- **Runtime Dependencies**:
  - PostgreSQL 14 (notif_db) — notification templates and delivery records
  - Redis Cluster — async job queue for email/push dispatch; ALSO session validation
  - auth-service — validates user identity for targeted notifications
- **Dependents**: api-gateway (notification trigger API)
- **SLA**: 99.90% uptime | P0 response: 5 min | PagerDuty: @platform-oncall
- **Recent Incidents**: INC-2026-006 (OOM / Redis connection pool exhaustion, June 2); fixed in v1.8.1 (PROJ-122, commit e5f4a77). Redis pool saturation alert added (PROJ-133).

---

## search-service

- **Owner**: Ana Lima (ana.lima@acme.internal)
- **Team**: Platform Infrastructure
- **Tech Stack**: Python 3.11, FastAPI, Elasticsearch 8.x
- **Runtime Dependencies**:
  - Elasticsearch cluster — full-text search index for products and content
  - api-gateway — all traffic routed through the gateway; subject to rate limiting (PROJ-072: 1000 req/min per authenticated client)
- **Dependents**: frontend product search, recommendation engine
- **SLA**: 99.5% uptime | P0 response: 15 min | PagerDuty: @platform-oncall
- **Current Issues**: PROJ-158 — crawl process sends ~2400 req/min during peak windows, exceeding the 1000 req/min API gateway rate limit. Crawler shifted to off-peak hours (01:00–05:00 UTC) as interim fix (commit a1b2c3d4). Permanent fix pending.

---

## data-pipeline

- **Owner**: Ravi Mehta (ravi.mehta@acme.internal)
- **Team**: Data Engineering
- **Tech Stack**: Python 3.11, Apache Airflow, S3 (data lake), PostgreSQL 14 (payments_db, read-only replica)
- **Runtime Dependencies**:
  - S3 — raw data landing zone; DAGs use date-partitioned paths (e.g., s3://acme-data/events/2026/06/15/)
  - PostgreSQL payments_db (read-only) — financial data aggregation
- **Dependents**: analytics dashboards, compliance reporting
- **SLA**: 99.0% uptime | P0 response: 30 min | PagerDuty: @data-oncall
- **Recent Issues**: PROJ-155 — throughput degradation June 10–12 caused by S3 path glob bug at date rollover. Fixed in commit e5f6a7b8. Monitor Grafana data-pipeline dashboard for 48 hours after any date rollover.

---

## api-gateway

- **Owner**: Ana Lima (ana.lima@acme.internal)
- **Team**: Platform Infrastructure
- **Tech Stack**: Go 1.21, Nginx, Lua rate-limit plugins
- **Runtime Dependencies**:
  - auth-service — token validation for all authenticated routes
  - Redis Cluster — rate limit counters (PROJ-072; token bucket algorithm)
  - All backend services (auth, payments, notification, search)
- **SLA**: 99.99% uptime | P0 response: 2 min | PagerDuty: @platform-oncall
- **Rate Limits** (PROJ-072): 1000 req/min per authenticated user, 100 req/min for unauthenticated. Service-to-service exceptions not yet implemented — see PROJ-158.

---

## Blast Radius Matrix

| Service down | Directly affected | Cascades to |
|---|---|---|
| auth-service | All JWT validation | payments (401s), notification (auth failures), api-gateway (auth routes fail) |
| Redis Cluster | auth-service (sessions), notification-service (queue) | All services that call auth; delayed notifications |
| payments-service | Checkout, payment flows | api-gateway (payments routes fail) |
| PostgreSQL auth_db | auth-service | Same as auth-service |
| api-gateway | All external traffic | All services (no public access) |

If Redis Cluster goes down: page @auth-oncall (Liam Torres) AND @platform-oncall (James Okonkwo). Both auth-service and notification-service are critically impacted. See PROJ-160 for the planned maintenance window.
