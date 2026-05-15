---
jira_id: VWO-5008
summary: Login 2FA code not accepted after 30s delay
status: Open
priority: P0
severity: Blocker
module: Login
reporter: bappi.chokhani
assignee: qa.lead
labels: bug, login, regression
created: 2025-04-15
updated: 2025-07-21
---

# VWO-5008: Login 2FA code not accepted after 30s delay

## Description

When testing the Login module, the following issue was observed:

Login 2FA code not accepted after 30s delay. This bug affects the core login functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Login section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The login feature should work correctly without errors.

## Actual Behavior

Login 2FA code not accepted after 30s delay. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 16% of users using the Login module.
