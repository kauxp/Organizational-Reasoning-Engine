# Compliance & Data Governance Policy

Document ID: COMPLIANCE-001  
Owner: Keiko Tanaka (keiko.tanaka@acme.internal), Legal/Compliance  
Last updated: June 2026

---

## Data Retention

### User Activity Logs
- **Hot storage**: 90 days in Elasticsearch (queryable, full-text indexed)
- **Cold storage**: Archived to S3 after 90 days; retained for 2 years total
- **PII handling**: All PII fields (email, phone, credit card patterns) are masked at write time by the log-scrubber middleware (PROJ-085, deployed May 15, 2026). Masking is irreversible — raw PII never lands in Elasticsearch.
- **Legal hold**: Retention can be extended by the data-governance team for active legal hold requests. Contact data-governance@acme.internal.

### Payment Transaction Records
- **Retention**: 7 years from transaction date, per financial regulation requirements
- **Storage**: PostgreSQL payments_db (hot, 2 years), S3 archive (years 2–7)
- **Exemption from GDPR deletion**: Payment records subject to 7-year financial hold are exempt from GDPR erasure requests until the retention period expires.

### Audit Logs (SOC2)
- **Retention**: Indefinite for immutable audit trail; WAL archived to S3
- **Scope**: All write operations on sensitive resources (payments, user accounts)
- **Implementation**: PROJ-115 (in progress, required before SOC2 audit September 2026)

---

## GDPR — Right to Erasure (Article 17)

### Process
1. User submits deletion request to privacy@acme.internal or via in-app settings.
2. Data governance team acknowledges within 3 business days.
3. **Response deadline**: 30 days from request receipt (hard legal deadline).
4. Deletion cascades across: auth_db (user accounts, credentials), notif_db (notification preferences, delivery history), payments_db (PII fields only — transaction amounts/IDs retained for financial compliance), Elasticsearch (activity logs for the user).

### Current Status (June 2026)
- **PROJ-162** (in progress, owner: Keiko Tanaka): Automated GDPR deletion API. auth_db and notif_db deletion working in staging. payments_db cascade in development. ETA for production: June 30, 2026.
- **Until PROJ-162 ships**: Deletions require manual DBA intervention. Submit requests to the data-governance team. Average processing time: 5–10 business days manually vs. target <1 day automated.
- SOC2 Type II audit (September 2026) requires PROJ-162 to be complete.

### Exemptions
- Payment records within 7-year financial retention window — delete PII fields only (name, email, address); retain transaction amounts and IDs.
- Records under active legal hold.

---

## PII Masking

Implemented in PROJ-085 (deployed May 15, 2026). The log-scrubber middleware runs in all services and redacts:
- Email addresses → `[EMAIL_REDACTED]`
- Phone numbers (E.164 and local formats) → `[PHONE_REDACTED]`
- Credit card patterns (PAN, partial) → `[CARD_REDACTED]`
- SSN-like patterns → `[SSN_REDACTED]`

Masking runs at write time before the log reaches any storage backend. This is a compliance hard requirement — never disable the log-scrubber without written compliance approval. See PROJ-085 comments for verification status.

---

## SOC2 Type II Audit

- **Target**: September 2026
- **Key requirements**:
  - Immutable audit trail for all write operations on sensitive data (PROJ-115, ADR-005)
  - GDPR deletion capability (PROJ-162)
  - PII masking in all services (PROJ-085 — complete)
  - Evidence of access control reviews (annual, coordinated by Security team)
- **Current blockers**: PROJ-115 (audit log service) and PROJ-162 (GDPR deletion API) must both be complete before audit.

---

## Contacts

| Topic | Contact |
|---|---|
| Data retention questions | data-governance@acme.internal |
| GDPR deletion requests | privacy@acme.internal |
| Legal holds | legal@acme.internal |
| SOC2 questions | Keiko Tanaka |
| PII masking issues | Keiko Tanaka |
