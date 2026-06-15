# On-Call Rotation

## Current Week (June 9–15, 2026)

| Team | Primary | Secondary |
|---|---|---|
| Identity Platform (auth-service) | Liam Torres | Priya Nair |
| Payments Platform | Sarah Chen | Ravi Mehta |
| Core Platform (notifications, gateway) | James Okonkwo | Ana Lima |
| Data Engineering | Ravi Mehta | Keiko Tanaka |

## Rotation Schedule
- Rotations run Monday 09:00 UTC → Monday 09:00 UTC
- Each engineer is primary ~1 week per 5-week cycle
- Secondary provides backup if primary unreachable after 5 minutes

## Handoff Checklist
Before handing off to the next on-call:
- [ ] Review open P0/P1 incidents and their status
- [ ] Document any unusual system behavior observed this week
- [ ] Confirm all monitoring alerts are properly configured
- [ ] Update the #on-call-handoff Slack channel with notes

## Tools
- **Alerting**: PagerDuty — app.pagerduty.com/acme
- **Dashboards**: Grafana — grafana.acme.internal
- **Logs**: Datadog — app.datadoghq.com
- **Traces**: Jaeger — jaeger.acme.internal
- **Runbooks**: This wiki, /incidents Slack channel

## SLA Targets
| Service | Uptime Target | Response Time SLA |
|---|---|---|
| auth-service | 99.95% | P0: 5 min, P1: 15 min |
| payments-service | 99.99% | P0: 2 min, P1: 10 min |
| notification-service | 99.90% | P0: 5 min, P1: 30 min |

## Escalation Path
1. Primary on-call
2. Secondary on-call (+5 min)
3. Engineering Manager (+15 min)
4. VP Engineering (+30 min for P0 only)

## Swap / Coverage
Request on-call swaps in #on-call-scheduling at least 48 hours in advance.
Emergency coverage: contact your manager directly.
