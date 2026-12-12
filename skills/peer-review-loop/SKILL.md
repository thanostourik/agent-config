---
name: peer-review-loop
description: Use when the user asks for a peer review loop or wants changes reviewed, fixed and verified.
---

# Peer review loop

You are the main agent. Reviewers only report findings. You decide what
warrants a fix, make the changes and verify them. Leave pushes and PR updates
to the caller.

## Set up

Review the branch against the PR base, or `origin/main` without a PR.
Keep a ledger at `.plans/scratch/<branch>/review-ledger.md`. Start a section
for each loop with the target. For a follow-up, use the previous loop's last
reviewed commit as the base if it is still on the branch. Otherwise review the
whole branch. An explicit user target takes precedence. Record the starting
diff size with `git diff --shortstat <base>...HEAD`.

## Run a round

1. Commit your changes and record HEAD. Run [peer-review](../peer-review/SKILL.md)
   with the named reviewers or its defaults. In later rounds use all remaining
   active reviewers. Each round covers the full diff from the chosen base to
   the current HEAD.
2. Keep the review blind. Give reviewers the target and read-only instructions.
   Omit requirements, author notes, the ledger and previous findings.
3. Wait for all reviewers before editing. Check each finding against the code
   and requirements. Decide severity and whether the benefit justifies the
   change. Decline false positives and disproportionate changes with a reason.
   Record unrelated or pre-existing issues as out of scope.
4. Fix accepted issues. Exercise each behavior change with a focused check,
   then commit. Record the finding, reviewers, severity, decision, reason
   and commit in the ledger. Combine duplicates. Recheck recurring bugs and
   revisit declined findings if the relevant code or evidence changed.

## If a reviewer fails

If the initial list is empty, tell the user and stop.
Retry a failed review once. Drop unavailable reviewers and those that fail
twice for the rest of the loop. Continue while at least one reviewer succeeds.

If none remain, try the first available fallback on this same round and keep
it for later rounds. Use the user's fallback list or
`{{defaults.fallback_reviewers}}` (`none` means empty). Respect explicit
reviewer restrictions. If no eligible reviewer can run, ask the user how to
proceed. A round with no completed review cannot be clean.

## When to stop

The budget is **{{defaults.round_budget}} rounds**. Extend it to
**{{defaults.extended_round_budget}} rounds** for a confirmed high-severity
issue involving security, permissions, authentication, data loss, state or
concurrency. A user-specified budget overrides both.

A round is clean when you decide no finding warrants another round. Stop then. Usually a
medium or high severity fix deserves another review and a low severity fix
doesn't. Explain exceptions. At the budget limit, finish accepted fixes and
verify them even if another review is unavailable. Record the last commit
reviewers actually inspected in the ledger.

## Verify the result

Run the project's verification process on the final commit. Save screenshots,
transcripts and command output with exit codes in
`.plans/scratch/<branch>/proof/`.

Use peer-review's custom prompt with a fresh instance of the first active
reviewer. Give it only the original ticket or user request verbatim (or
`.plans/scratch/<branch>/criteria.md` if neither exists), raw evidence paths
and this question:

> For each criterion, does the evidence show it working? Answer "shown",
> "not shown" or "shows a bug" and cite the file.

Gather missing proof and repeat the evidence check once. If you confirm a bug,
fix it, run another round if budget remains and verify again.

## Report

Summarize the target, follow-up status, diff size before and after, each
round's commit and result, and why you stopped. For each reviewer, give the model,
tool and number of rounds they completed in this loop. Note failures and
replacements. List fixes, declines with reasons, out-of-scope issues, unresolved
findings, fixes made after the last review and each criterion's evidence verdict.
