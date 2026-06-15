# Architecture Decision Records (ADR)

## ADR-001: Decompose Monolith into Microservices (January 2024)

**Status**: Accepted  
**Decision Makers**: Sarah Chen (VP Eng), Platform Team  

### Context
The monolith had grown to ~800K LOC. A single deployment pipeline took 45 minutes. A bug in billing caused downtime for unrelated features (user profile, notifications). The payments team needed 8 deployments per day but was blocked by shared release cycles. Horizontal scaling was all-or-nothing.

### Decision
Phase the extraction of services in order of blast radius:
- Phase 1 (Q1 2024): auth-service and payments-service
- Phase 2 (Q2 2024): notification-service
- Phase 3 (Q3 2024): remaining services

### Consequences
- Reduced deployment time per service from 45 min to under 5 min
- Independent scaling of high-traffic services
- Added operational overhead: service discovery, distributed tracing, inter-service auth

---

## ADR-002: Use PostgreSQL as the Primary OLTP Database (March 2024)

**Status**: Accepted  
**Decision Makers**: Ravi Mehta, Sarah Chen  

### Context
The monolith used MySQL. During extraction, we evaluated switching to PostgreSQL for better JSON support, richer indexing (GIN, BRIN), and native array types.

### Decision
All new microservices use PostgreSQL 14+. Each service owns its own database schema (database-per-service pattern). Shared databases are prohibited.

### Consequences
- Better query planner leads to 20–30% query time improvement vs MySQL
- Logical replication simplifies CDC pipelines
- Higher operational expertise required

---

## ADR-003: Use Redis Cluster for Session Storage (June 2025)

**Status**: Accepted  
**Decision Makers**: Liam Torres, Sarah Chen  

### Context
auth-service previously stored sessions in-memory. This prevented horizontal scaling — a user would get logged out if their pod was replaced. Memcached was evaluated as an alternative.

### Decision
Adopt Redis Cluster for session storage. Reasons:
1. Redis persistence (RDB snapshots) — sessions survive pod restarts
2. Per-key TTL — aligns with JWT expiry model without additional cron jobs
3. Redis Cluster already deployed for rate-limiting (shared operational cost)
4. Memcached lacks persistence and per-key TTL semantics

### Implementation
- Session TTL = JWT expiry (24 hours)
- Redis Cluster with 3 primary nodes, 3 replicas
- Implemented in PROJ-060

### Consequences
- auth-service can now scale horizontally
- Session data persists across deployments
- Added Redis as a critical dependency for auth-service availability

---

## ADR-004: Adopt OpenTelemetry for Distributed Tracing (May 2026)

**Status**: In Progress  
**Decision Makers**: Ana Lima, SRE Team  

### Context
Incident diagnosis (e.g., INC-2026-006) required manually correlating logs across services. Without distributed traces, root cause identification takes 30–60 minutes longer than necessary.

### Decision
Instrument all services with OpenTelemetry SDK (Python). Use Jaeger as the tracing backend. Trace context propagated via W3C TraceContext headers.

### Implementation
- PROJ-130 tracks instrumentation per service
- auth-service and payments-service instrumented; notification-service in progress

---

## ADR-005: Adopt SOC2 Type II Audit Trail Requirements (June 2026)

**Status**: In Progress  
**Decision Makers**: Keiko Tanaka, Legal/Compliance  

### Context
Acme Corp is pursuing SOC2 Type II certification. This requires an immutable audit trail for all write operations on sensitive resources (payments, user accounts).

### Decision
Build a dedicated audit-log service using an append-only PostgreSQL table with WAL archiving to S3. All write operations on sensitive models emit audit events via interceptors.

### Implementation
- PROJ-115 tracks development
- Required before SOC2 audit in September 2026
