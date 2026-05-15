---
jira_id: VWO-5005
summary: Admin user cannot reset passwords for sub-accounts
status: Resolved
priority: P2
severity: Major
module: Admin
reporter: neha.sharma
assignee: qa.lead
labels: bug, admin, regression
created: 2025-08-18
updated: 2025-05-06
---

# VWO-5005: Admin user cannot reset passwords for sub-accounts

## Description

When testing the Admin module, the following issue was observed:

Admin user cannot reset passwords for sub-accounts. This bug affects the core admin functionality and has been
reported by multiple users in production.

## Steps to Reproduce

1. Log in to app.vwo.com as an admin user
2. Navigate to the Admin section
3. Perform the standard workflow
4. Observe the unexpected behavior

## Expected Behavior

The admin feature should work correctly without errors.

## Actual Behavior

Admin user cannot reset passwords for sub-accounts. The system fails to handle the scenario properly.

## Environment

- Browser: Chrome 120, Safari 17, Firefox 121
- OS: macOS Sonoma, Windows 11
- VWO Plan: Enterprise

## Impact

This issue affects approximately 24% of users using the Admin module.
