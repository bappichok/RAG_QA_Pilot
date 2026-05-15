---
jira_id: VWO-5009
summary: Dashboard date picker resets on page refresh
status: In Progress
priority: P2
severity: Major
module: Dashboard
reporter: pramod.dutta
assignee: dev.team1
labels: bug, dashboard, regression
created: 2025-07-06
updated: 2025-09-03
---

# VWO-5009: Dashboard date picker resets on page refresh

## Description

When testing the Dashboard module, the following issue was observed:

Dashboard date picker resets on page refresh. This bug affects the core dashboard functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Dashboard section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The dashboard feature should work correctly without errors.

## Actual Behavior

Dashboard date picker resets on page refresh. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 21% of users using the Dashboard module.
