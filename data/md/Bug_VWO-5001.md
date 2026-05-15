---
jira_id: VWO-5001
summary: Login page shows blank screen on Safari 17
status: Open
priority: P0
severity: Blocker
module: Login
reporter: ankit.patel
assignee: dev.team2
labels: bug, login, regression
created: 2025-02-19
updated: 2025-03-12
---

# VWO-5001: Login page shows blank screen on Safari 17

## Description

When testing the Login module, the following issue was observed:

Login page shows blank screen on Safari 17. This bug affects the core login functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Login section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The login feature should work correctly without errors.

## Actual Behavior

Login page shows blank screen on Safari 17. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 14% of users using the Login module.
