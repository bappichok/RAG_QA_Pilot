---
jira_id: VWO-5015
summary: Login SSO redirect loop with Okta integration
status: Open
priority: P0
severity: Blocker
module: Login
reporter: neha.sharma
assignee: dev.team2
labels: bug, login, regression
created: 2025-04-08
updated: 2025-12-04
---

# VWO-5015: Login SSO redirect loop with Okta integration

## Description

When testing the Login module, the following issue was observed:

Login SSO redirect loop with Okta integration. This bug affects the core login functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Login section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The login feature should work correctly without errors.

## Actual Behavior

Login SSO redirect loop with Okta integration. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 19% of users using the Login module.
