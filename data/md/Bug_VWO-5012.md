---
jira_id: VWO-5012
summary: Admin audit log pagination returns 500 error
status: Open
priority: P0
severity: Blocker
module: Admin
reporter: bappi.chokhani
assignee: dev.team2
labels: bug, admin, regression
created: 2025-11-11
updated: 2025-02-27
---

# VWO-5012: Admin audit log pagination returns 500 error

## Description

When testing the Admin module, the following issue was observed:

Admin audit log pagination returns 500 error. This bug affects the core admin functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Admin section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The admin feature should work correctly without errors.

## Actual Behavior

Admin audit log pagination returns 500 error. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 29% of users using the Admin module.
