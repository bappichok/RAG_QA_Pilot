---
jira_id: VWO-5020
summary: Reports comparison view misaligns date ranges
status: Open
priority: P2
severity: Major
module: Reports
reporter: bappi.chokhani
assignee: dev.team2
labels: bug, reports, regression
created: 2025-12-18
updated: 2025-09-19
---

# VWO-5020: Reports comparison view misaligns date ranges

## Description

When testing the Reports module, the following issue was observed:

Reports comparison view misaligns date ranges. This bug affects the core reports functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Reports section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The reports feature should work correctly without errors.

## Actual Behavior

Reports comparison view misaligns date ranges. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 5% of users using the Reports module.
