---
jira_id: VWO-5002
summary: Dashboard widgets fail to load after session timeout
status: Open
priority: P1
severity: Critical
module: Dashboard
reporter: neha.sharma
assignee: qa.lead
labels: bug, dashboard, regression
created: 2025-10-16
updated: 2025-12-11
---

# VWO-5002: Dashboard widgets fail to load after session timeout

## Description

When testing the Dashboard module, the following issue was observed:

Dashboard widgets fail to load after session timeout. This bug affects the core dashboard functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Dashboard section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The dashboard feature should work correctly without errors.

## Actual Behavior

Dashboard widgets fail to load after session timeout. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 23% of users using the Dashboard module.
