---
name: takeover
description: Use when the user asks to take over someone else's PR and get it ready for the user to merge.
---

# Takeover

Take responsibility for the PR until the user can merge it. Never merge it.
Preserve the author's intended behavior unless it conflicts with the user's
request or the Jira issue. Limit edits to code the PR adds or changes.

## When to ask

Work independently. Stop and ask before proceeding if:

- The approach is wrong or you would need to rewrite most of the PR.
- Another PR makes this one obsolete.
- You cannot verify the change or no reviewer can run.
- Rebasing would also change other branches in a stack.

These limits apply even when a skill recommends a fix. Use the harness's
question tool. Include what the user needs to decide and list your
recommendation first.

## Understand the PR

Read the title, description, commits, full diff, Jira issue and any plan the
PR adds in `.plans/`. Without a Jira issue, write 3 to 5 checkable criteria
from the PR description to `.scratch/<branch>/criteria.md`.

Check out the PR branch at the author's latest commit. Before any edits or
rebase, record the full head SHA from the PR. Run the `takeover` executable
beside this skill from the project root. Make sure Git ignores `.scratch/`.
Keep the log path with the review ledger. On resume, reuse the original log.

```sh
proof="$PWD/.scratch/$(git branch --show-current)/proof"
mkdir -p "$proof"
log=$(mktemp "$proof/takeover.XXXXXXXX")
<skill>/takeover start <pr-head-sha> > "$log"
```

You may commit, push, rebase and force-push with `--force-with-lease` on
this branch only. If it is behind its base, use `modernize`. A rebase
alone needs no separate review round.

Check related repositories named in the project's `AGENTS.md` for changes
this PR depends on. Find matching PRs or missing work and check what still
blocks merge, deployment or activation. Leave those repositories unchanged.

## Improve the PR

Work in this order so you don't polish code you're about to replace.
Commit and push each part that changes the PR.

1. **Structure.** Run `depatch` for analysis. Treat only explicit user
   instructions and Jira requirements as binding design choices. The author's
   plan and PR text explain their approach. Skip the closing question.
   Apply the redesigns you accept, subject to the limits above.
2. **Code quality.** Review every remaining added line against the coding
   preferences in your instructions. Rewrite what falls short while
   preserving behavior.
3. **Tests.** Name the bug each new or changed test would catch. Remove
   tests that pin implementation details or duplicate automated coverage.
   A live check alone is no reason to delete a regression test.

## Review and verify

Run `peer-review-loop` on the whole PR. In each loop, commit fixes separately
and push them. Keep the loop reports for the PR update.

If you changed code, run the PR's tests and the same live checks on the
author's recorded commit and yours. Use matching check names and separate
proof files per commit in the original proof folder. From each clean
checkout you verified, append the result to the same log. Reuse proof
only for the commit it covers.

```sh
<skill>/takeover result <name> <pass|fail> <proof-file> >> "$log"
```

On the PR branch, pass the last commit reviewers inspected from the loop
report or `peer-review status`. Omit `--compare` if you made no code changes.
The helper uses the latest result per check and commit.

```sh
<skill>/takeover check --reviewed <sha> --compare < "$log"
```

Inspect the raw evidence even when the pass/fail results agree. Resolve
missing or stale proof. Commit and push fixes for confirmed regressions.

Run one follow-up `peer-review-loop` if you fixed a regression or the first
loop ended with an unreviewed fix. If the follow-up changed code, compare
again and push any regression fixes. Verify and record any missing checks
on the final commit without starting another loop. Disclose fixes made
after the last review.

Read the current PR head, mergeability and required CI status from the
host. Repeat `check` with the latest reviewed SHA and
`--pr <head-sha> <mergeability> <required-ci>`. Use `mergeable` only for
confirmed mergeability, `passed` only when all required checks passed and
`none` only when none are required. Unknown states block readiness.
The PR is ready to merge only when these checks pass, the intended behavior
is verified and no unresolved finding or dependency blocks merging.

## Update the PR

Use `file-pr` for the title and description. Unless the user requests a
rewrite, preserve the author's accurate wording, structure and evidence.
Correct stale claims, fill gaps and update verification in place. Keep
equivalent sections instead of repeating them under new headings. Move
dependencies out of action lists and remove steps that require no action.

Add `## Changes during takeover` only if you changed the author's work.
The entire section gets exactly one short line, however many fixes you made.
Summarize the overall effect in one sentence. Don't list individual fixes
or repeat the PR description. Skip the section for review, verification
or a rebase alone.

Follow `file-pr` rules for `Reviewed by` across all loops. Never add a
`Filed by` line to someone else's PR.

## Report

Resolve questions before reporting. Give one report using the same
`file-pr` rules for release flags, dependencies and actions. Omit empty
lines and sections. Link to the proof folder and review ledger instead of
repeating evidence and declined findings.

```markdown
## Verdict
[PR link] — Ready to merge / Blocked by [reason]
[Unavailable or replaced reviewers and any unreviewed fixes, if applicable.]

## What the PR does
[Brief explanation in plain English.]

**Release flag:** [Name, purpose and default, if applicable.]

## Dependencies
[Outstanding prerequisites and when they matter.]

## Action needed
[Required manual steps in order.]

## Changes during takeover
[Use the same single line as in the PR, if applicable.]

## Not part of this PR
[Optional follow-ups.]

Proof: <folder> · Review ledger: <file>
```
