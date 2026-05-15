---
jira_id: VWO-5017
summary: Heatmap screenshot capture fails on lazy-loaded pages
status: Open
priority: P1
severity: Critical
module: Heatmaps
reporter: bappi.chokhani
assignee: qa.lead
labels: bug, heatmaps, regression
created: 2025-09-01
updated: 2025-12-02
---

# VWO-5017: Heatmap screenshot capture fails on lazy-loaded pages

## Description

When testing the Heatmaps module, the following issue was observed:

Heatmap screenshot capture fails on lazy-loaded pages. This bug affects the core heatmaps functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Heatmaps section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The heatmaps feature should work correctly without errors.

## Actual Behavior

Heatmap screenshot capture fails on lazy-loaded pages. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 17% of users using the Heatmaps module.
