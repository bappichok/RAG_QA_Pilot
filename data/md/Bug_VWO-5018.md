---
jira_id: VWO-5018
summary: Campaign scheduling timezone offset by 1 hour
status: In Progress
priority: P2
severity: Major
module: Campaigns
reporter: pramod.dutta
assignee: frontend.team
labels: bug, campaigns, regression
created: 2025-09-16
updated: 2025-05-22
---

# VWO-5018: Campaign scheduling timezone offset by 1 hour

## Description

When testing the Campaigns module, the following issue was observed:

Campaign scheduling timezone offset by 1 hour. This bug affects the core campaigns functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Campaigns section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The campaigns feature should work correctly without errors.

## Actual Behavior

Campaign scheduling timezone offset by 1 hour. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 29% of users using the Campaigns module.
