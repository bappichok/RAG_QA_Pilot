---
jira_id: VWO-5019
summary: Settings API key rotation does not invalidate old keys
status: Open
priority: P0
severity: Blocker
module: Settings
reporter: ankit.patel
assignee: frontend.team
labels: bug, settings, regression
created: 2025-03-02
updated: 2025-11-04
---

# VWO-5019: Settings API key rotation does not invalidate old keys

## Description

When testing the Settings module, the following issue was observed:

Settings API key rotation does not invalidate old keys. This bug affects the core settings functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Settings section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The settings feature should work correctly without errors.

## Actual Behavior

Settings API key rotation does not invalidate old keys. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 16% of users using the Settings module.
