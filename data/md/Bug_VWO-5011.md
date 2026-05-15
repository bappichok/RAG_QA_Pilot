---
jira_id: VWO-5011
summary: Campaign A/B test variation weights not saving
status: Open
priority: P1
severity: Critical
module: Campaigns
reporter: pramod.dutta
assignee: qa.lead
labels: bug, campaigns, regression
created: 2025-12-21
updated: 2025-05-15
---

# VWO-5011: Campaign A/B test variation weights not saving

## Description

When testing the Campaigns module, the following issue was observed:

Campaign A/B test variation weights not saving. This bug affects the core campaigns functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Campaigns section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The campaigns feature should work correctly without errors.

## Actual Behavior

Campaign A/B test variation weights not saving. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 30% of users using the Campaigns module.
