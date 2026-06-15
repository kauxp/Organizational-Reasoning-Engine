# Incident Response Runbook

## Severity Levels

| Level | Definition | Response Time | Examples |
|---|---|---|---|
| P0 | Total service outage, data loss risk | 5 min | Payments down, auth down |
| P1 | Significant degradation, partial outage | 15 min | Latency >2s, >10% error rate |
| P2 | Minor degradation, workaround exists | 1 hour | Single region slow |
| P3 | Cosmetic/informational | Next business day | Non-critical alerts |

## Incident Response Steps

### 1. Acknowledge
- Acknowledge the PagerDuty alert within SLA
- Join #incidents Slack channel
- Announce: "I'm on it — [Name] investigating [service] [symptom]"

### 2. Triage
- Check Grafana dashboard for the affected service
- Review recent deployments (last 2 hours) in the release log
- Check Chroma error rates and pod OOM events in k8s

### 3. Communicate
- Post initial status in #incidents every 10 minutes
- For P0/P1: notify @eng-leads immediately
- Update status page within 15 minutes of P0 confirmation

### 4. Remediate
- If caused by a recent deployment: **rollback first, investigate second**
- Common rollback: `kubectl rollout undo deployment/<service>`
- Document all actions taken in the incident timeline

### 5. Resolve
- Confirm resolution with metrics (error rate < 0.1%, latency < baseline)
- Post resolution message in #incidents
- Update status page

### 6. Post-Mortem
- Required for all P0 and P1 incidents
- Write post-mortem within 48 hours using the template in /docs/post-mortems/TEMPLATE.md
- Include: timeline, root cause, impact, action items with owners and due dates
- Review in weekly engineering meeting

## Common Runbooks

### OOM / Memory Leak
1. Check Grafana memory graphs — which pod/container is growing?
2. Check recent PRs touching connection pools, caches, or streaming logic
3. Rollback to last stable version
4. Add memory limit alert to prevent recurrence

### Latency Spike
1. Check if latency spike correlates with a deployment or config change
2. Check database slow query log
3. Verify index health: `EXPLAIN ANALYZE` on suspected queries
4. Check external dependency latency (Redis, downstream services)

### Auth Failures / JWT Issues
1. Verify auth-service health and Redis session store connectivity
2. Check JWT expiry configuration in auth_config.yaml
3. Check for recent changes to token_factory.py
4. Rollback auth-service if a recent deploy is suspected

## On-Call Schedule
See the on-call rotation wiki page for current assignments.
Rotation changes require 48 hours notice via #on-call-scheduling.
