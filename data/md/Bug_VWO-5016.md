---
jira_id: VWO-5016
summary: Dashboard real-time visitor count shows negative
status: Resolved
priority: P2
severity: Major
module: Dashboard
reporter: pramod.dutta
assignee: dev.team2
labels: bug, dashboard, regression
created: 2025-07-04
updated: 2025-03-21
---

# VWO-5016: Dashboard real-time visitor count shows negative

## Description

When testing the Dashboard module, the following issue was observed:

Dashboard real-time visitor count shows negative. This bug affects the core dashboard functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Dashboard section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The dashboard feature should work correctly without errors.

## Actual Behavior

Dashboard real-time visitor count shows negative. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 39% of users using the Dashboard module.
