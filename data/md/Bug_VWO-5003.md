---
jira_id: VWO-5003
summary: Heatmap click data missing for mobile viewport
status: In Progress
priority: P0
severity: Blocker
module: Heatmaps
reporter: neha.sharma
assignee: frontend.team
labels: bug, heatmaps, regression
created: 2025-05-24
updated: 2025-09-15
---

# VWO-5003: Heatmap click data missing for mobile viewport

## Description

When testing the Heatmaps module, the following issue was observed:

Heatmap click data missing for mobile viewport. This bug affects the core heatmaps functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Heatmaps section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The heatmaps feature should work correctly without errors.

## Actual Behavior

Heatmap click data missing for mobile viewport. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 30% of users using the Heatmaps module.
