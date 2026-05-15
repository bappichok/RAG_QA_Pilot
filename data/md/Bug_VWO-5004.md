---
jira_id: VWO-5004
summary: Campaign goal tracking returns zero conversions
status: Open
priority: P1
severity: Critical
module: Campaigns
reporter: neha.sharma
assignee: frontend.team
labels: bug, campaigns, regression
created: 2025-08-20
updated: 2025-12-26
---

# VWO-5004: Campaign goal tracking returns zero conversions

## Description

When testing the Campaigns module, the following issue was observed:

Campaign goal tracking returns zero conversions. This bug affects the core campaigns functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Campaigns section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The campaigns feature should work correctly without errors.

## Actual Behavior

Campaign goal tracking returns zero conversions. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 32% of users using the Campaigns module.
