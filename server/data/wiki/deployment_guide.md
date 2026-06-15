# Deployment Guide

## Overview
All services are deployed to Kubernetes (EKS) using GitHub Actions CI/CD pipelines. Deployments are gated by automated tests and require peer review.

## Release Process

### Standard Release
1. Merge PR to `main` branch
2. CI runs: unit tests → integration tests → build Docker image → push to ECR
3. Staging deployment triggers automatically
4. Run smoke tests against staging: `make smoke-test ENV=staging`
5. Manual approval in GitHub Actions for production deploy
6. Production deploy uses rolling update strategy (zero downtime)
7. Monitor error rates and latency for 30 minutes post-deploy

### Hotfix Release
1. Branch from `main`: `git checkout -b hotfix/<description>`
2. Make minimal targeted fix
3. CI must pass (same gates as standard)
4. Hotfix PRs require only one reviewer (vs two for standard)
5. Deploy to staging, verify fix, then production
6. Cherry-pick to any active release branches

## Environment Variables
- All secrets are stored in AWS Secrets Manager
- Environment-specific config in `config/<env>.yaml`
- Never commit secrets or API keys to the repository

## Rollback Procedure
```bash
# Instant rollback to previous version
kubectl rollout undo deployment/<service-name> -n production

# Roll back to a specific revision
kubectl rollout undo deployment/<service-name> --to-revision=<N> -n production

# Check rollout status
kubectl rollout status deployment/<service-name> -n production
```

## Database Migrations
- Migrations run automatically on deploy (Alembic for Python services)
- All migrations must be backward-compatible with the previous service version
- Use `expand/contract` pattern for breaking schema changes
- Always test migration rollback in staging before production

## Service Dependencies
| Service | Depends On |
|---|---|
| auth-service | PostgreSQL (auth_db), Redis Cluster |
| payments-service | PostgreSQL (payments_db), auth-service |
| notification-service | PostgreSQL (notif_db), Redis Cluster, auth-service |
| api-gateway | auth-service, all backend services |

## Health Checks
Every service exposes `/health` (liveness) and `/ready` (readiness).
Kubernetes probes are configured with:
- Liveness: 30s initial delay, 10s period
- Readiness: 5s initial delay, 5s period

## Current On-Call for Deployments
For production deployment approvals outside business hours, page @platform-oncall.
