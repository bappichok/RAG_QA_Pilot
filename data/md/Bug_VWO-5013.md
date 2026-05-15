---
jira_id: VWO-5013
summary: Reports filter by segment returns empty results
status: In Progress
priority: P2
severity: Major
module: Reports
reporter: neha.sharma
assignee: qa.lead
labels: bug, reports, regression
created: 2025-04-24
updated: 2025-04-06
---

# VWO-5013: Reports filter by segment returns empty results

## Description

When testing the Reports module, the following issue was observed:

Reports filter by segment returns empty results. This bug affects the core reports functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Reports section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The reports feature should work correctly without errors.

## Actual Behavior

Reports filter by segment returns empty results. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 36% of users using the Reports module.
