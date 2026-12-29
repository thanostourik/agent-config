---
name: peer-review-loop
description: Use when the user asks for a peer review loop or wants changes reviewed, fixed and verified.
---

# Peer review loop

You are the main agent. Reviewers only report findings. You decide what
warrants a fix, make the changes and verify them. Leave pushes and PR updates
to the caller.

## Set up

Run `work-phase start` in the app checkout. It resumes an open task.
Keep one count across commits, callers, simplifications and follow-ups.
Use `work-phase status` after interruption. Confirm delegates stopped and save
completed reports before releasing them with `peer-review --check`. Use `work-phase recover` for
dead local owners, then repeat interrupted work on stable inputs.
Run external checks with `work-phase run COMMAND [ARG...]`. Generated
`bin/verify` commands register themselves. Never wrap them twice.

Review the branch against the PR base, or `origin/main` without a PR.
Keep a ledger at `.scratch/<branch>/review-ledger.md`. Start a section
for each loop with the target. For a follow-up, use the previous loop's last
reviewed commit as the base if it is still on the branch. Otherwise review the
whole branch. An explicit user target takes precedence. Record the starting
diff size with `git diff --shortstat <base>...HEAD`.

## Run a round

1. Finish all edits and checks and commit. From edit, enter
   `work-phase focused` to freeze the commit. Run `work-phase review LIMIT`
   with the applicable round limit below and record the printed round
   and HEAD. Run [peer-review](../peer-review/SKILL.md)
   with the named reviewers or its defaults. In later rounds use all remaining
   active reviewers. Each round covers the full diff from the chosen base to
   the current HEAD.
2. Wait for all reviewers before editing. Check each finding against the code
   and requirements. Decide severity and whether the benefit justifies the
   change. Decline false positives and disproportionate changes with a reason.
   Record unrelated issues as out of scope. Before deferring a real issue,
   check that the receiving ticket or agreed work explicitly covers it.
   Otherwise keep it unresolved in the ledger and report.
3. For a reproduction enter `work-phase edit` then `work-phase focused`.
   Wait for completion. Enter `work-phase edit`, batch accepted fixes,
   then `work-phase focused` and exercise only their changed behaviors.
   Wait, enter `work-phase edit` and commit. Return to `work-phase focused`.
   Never overlap editing, checking or reviewing, including background jobs.
   Let the caller perform any planned simplification before the next round.
   Record the finding, reviewers, severity, decision, reason
   and commit in the ledger. Combine duplicates. Recheck recurring bugs and
   revisit declined findings if the relevant code or evidence changed.

## If a reviewer fails

If the initial list is empty, tell the user and stop.
Never retry a failed review. Drop that reviewer for the rest of the loop.
On the same round, start the replacement peer-review picks and keep it for
later rounds. Reviewers the user named have no replacement. Continue while at
least one reviewer succeeds.

If no reviewer can run, ask the user how to proceed. A round with no completed
review cannot be clean.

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

Under Tourik or takeover, return to the caller before this section.
Only the outer caller performs this section after all loops. Standalone,
do it yourself. Run `work-phase final "<review outcome>"`, then the
project's final verification once. With a `verify-<app>` skill, follow step 4 of
its "Check a change". Wait for completion. Save screenshots,
transcripts and command output with exit codes in
`.scratch/<branch>/proof/`.

A successful `verify` drive or look records the final result. For a project
without that runner, or when the change needs no drive, use `work-phase run`
for the final checks instead.
Enter `work-phase evidence`. Use peer-review's custom prompt with a fresh instance of the first active
reviewer. Give it only the original request and relevant tickets verbatim
(or `.scratch/<branch>/criteria.md` if neither exists), the agreed PR scope
and design, raw evidence paths and this question:

> Does the evidence show each outcome this PR owns? For each, answer
> "shown", "not shown" or "shows a bug" and cite the file.

After a failed final check, missing proof or a confirmed bug, return through
edit and focused before re-entering final. Later passes cannot clear a failure.
Repeat the evidence check at most once. Review fixes if rounds remain.
Resume final verification only for invalidated, new or unfinished checks.
Clean up even on failure. Standalone, end with `work-phase close`.

## Report

Summarize the target, follow-up status, diff size before and after, each
round's commit and result, and why you stopped. For each reviewer, give the model,
tool and number of rounds they completed in this loop. Note failures and
replacements. List fixes, declines with reasons, out-of-scope issues, unresolved
findings, fixes made after the last review and each criterion's evidence verdict.
