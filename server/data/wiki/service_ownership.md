# Service Ownership Map

## Overview
This document lists the owner, team, and escalation contacts for every production service at Acme Corp.

## Services

### auth-service
- **Owner**: Liam Torres (liam.torres@acme.internal)
- **Team**: Identity Platform
- **Manager**: Sarah Chen
- **PagerDuty**: @auth-oncall
- **Repo**: github.com/acme/auth-service
- **Slack Channel**: #auth-service
- **SLA**: 99.95% uptime

### payments-service
- **Owner**: Sarah Chen (sarah.chen@acme.internal)
- **Team**: Payments Platform
- **Secondary**: James Okonkwo (infrastructure issues)
- **PagerDuty**: @payments-oncall
- **Repo**: github.com/acme/payments-service
- **Slack Channel**: #payments-eng
- **SLA**: 99.99% uptime

### notification-service
- **Owner**: James Okonkwo (james.okonkwo@acme.internal)
- **Team**: Core Platform
- **PagerDuty**: @platform-oncall
- **Repo**: github.com/acme/notification-service
- **Slack Channel**: #notifications
- **SLA**: 99.9% uptime

### api-gateway
- **Owner**: Ana Lima (ana.lima@acme.internal)
- **Team**: Platform Infrastructure
- **PagerDuty**: @platform-oncall
- **Repo**: github.com/acme/api-gateway
- **Slack Channel**: #platform-infra

### data-pipeline
- **Owner**: Ravi Mehta (ravi.mehta@acme.internal)
- **Team**: Data Engineering
- **PagerDuty**: @data-oncall
- **Repo**: github.com/acme/data-pipeline
- **Slack Channel**: #data-eng

## Escalation Policy
1. Page the primary owner via PagerDuty.
2. If no response in 5 minutes, page the team on-call group.
3. If no response in 15 minutes, page the engineering manager.
4. For P0 incidents, always notify VP Engineering immediately.
