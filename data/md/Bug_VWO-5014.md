---
jira_id: VWO-5014
summary: Survey branching logic skips conditions
status: Open
priority: P1
severity: Critical
module: Surveys
reporter: neha.sharma
assignee: dev.team1
labels: bug, surveys, regression
created: 2025-10-20
updated: 2025-12-21
---

# VWO-5014: Survey branching logic skips conditions

## Description

When testing the Surveys module, the following issue was observed:

Survey branching logic skips conditions. This bug affects the core surveys functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Surveys section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The surveys feature should work correctly without errors.

## Actual Behavior

Survey branching logic skips conditions. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 37% of users using the Surveys module.
