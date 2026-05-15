---
jira_id: VWO-5007
summary: Survey widget overlaps with VWO bar on small screens
status: Open
priority: P2
severity: Major
module: Surveys
reporter: pramod.dutta
assignee: qa.lead
labels: bug, surveys, regression
created: 2025-03-17
updated: 2025-02-17
---

# VWO-5007: Survey widget overlaps with VWO bar on small screens

## Description

When testing the Surveys module, the following issue was observed:

Survey widget overlaps with VWO bar on small screens. This bug affects the core surveys functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Surveys section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The surveys feature should work correctly without errors.

## Actual Behavior

Survey widget overlaps with VWO bar on small screens. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 40% of users using the Surveys module.
