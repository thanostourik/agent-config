---
name: jira-workflow
description: Use when implementing or fixing a Jira ticket, merging its PRs, or updating its status or worklog.
---

# Jira workflow

Follow the user's explicit instructions over these defaults. A request to
investigate, discuss or plan leaves Jira unchanged. Never comment or change
the assignee unless asked.

## Identify the ticket

Use the user's ticket link to identify both the Jira site and issue key.
For a later merge, recover them from the conversation, branch name, PR title
or commits. Only use tickets the work implements. Ignore incidental references.

Use the configured Jira MCP servers and the sites listed by `foblet-jira`.
For a foblet site, follow that skill. With only a key, use the site established
for that ticket in the conversation or the sole configured site. If several
sites are configured and the context doesn't identify one, use the available
question tool to offer the candidate sites and wait for the user's choice.
If no question tool is available, ask in chat. Never guess or try another
site when a linked site is unavailable.

Read the ticket and check its current status and available transitions.
Use the site's equivalent transition, skip completed steps and never move
a ticket backwards. Ask if a transition or required field is ambiguous.

## Start work

When implementation begins, move the ticket to In Progress. Leave it open
when the PR is ready for review.

## Finish work

On a merge request, identify the tickets before branch cleanup. For each
ticket, check all related PRs across the thread, stacks and repositories,
including PRs omitted from this merge. Resolve it once all required PRs
are confirmed merged. If any remain open or their merge status is unclear,
leave it unresolved and say why. This skill never authorizes a merge.

Log work only when the user supplies a duration. For a merge, log it once
per ticket before resolving. Ask how to split a total across multiple tickets.
Never estimate elapsed time. If a write has an uncertain outcome, check Jira
before retrying to avoid duplicate worklogs.

Verify the resulting status and any requested worklog. Report the ticket key,
what changed and any unfinished steps.
