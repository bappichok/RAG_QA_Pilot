---
jira_id: VWO-5006
summary: Reports CSV export truncates data at 10000 rows
status: Open
priority: P1
severity: Critical
module: Reports
reporter: neha.sharma
assignee: dev.team1
labels: bug, reports, regression
created: 2025-07-09
updated: 2025-03-16
---

# VWO-5006: Reports CSV export truncates data at 10000 rows

## Description

When testing the Reports module, the following issue was observed:

Reports CSV export truncates data at 10000 rows. This bug affects the core reports functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Reports section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The reports feature should work correctly without errors.

## Actual Behavior

Reports CSV export truncates data at 10000 rows. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 37% of users using the Reports module.
