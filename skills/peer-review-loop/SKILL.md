---
name: peer-review-loop
description: Use when the user asks for a peer review loop or wants changes reviewed, fixed and verified.
---

# Peer review loop

You are the main agent. Reviewers only report findings. You decide what
warrants a fix, make the changes and verify them. Leave pushes and PR updates
to the caller.

## Set up

Commit the changes to review. Use the selection arguments from
[peer-review](../peer-review/SKILL.md#choose-reviewers), including any
explicit user choice. Start once per loop.

```sh
peer-review start <selection arguments> --base <base> --budget {{defaults.round_budget}} --extended {{defaults.extended_round_budget}}
```

- Use the PR base, or `origin/main` without a PR. For a follow-up add
  `--follow-up`. It uses the previous loop's last reviewed commit if still
  on this branch, otherwise the whole branch. If the previous loop exists
  only in the ledger, omit `--follow-up` and use that commit as `--base`
  if it is still an ancestor.
- An explicit user target wins. Omit `--follow-up` and give reviewers
  the exact scope.
- For a user-specified budget, pass only `--budget <n>`.
- Keep findings and decisions in `.scratch/<branch>/review-ledger.md`.
  Start a section per loop with its target. The script tracks rounds and
  reviewer counts beside the ledger. Use `peer-review status` to resume.
  Include any earlier rounds recorded only in the ledger when reporting
  branch totals.

## Run a round

1. Run the **Pending** reviewers in parallel as `peer-review` describes.
   Each reviews the full diff from the printed base to the round's commit.
   Keep the review blind. Omit requirements, author notes, the ledger and
   previous findings.
2. Wait for all results before editing. Judge completion by the report as
   `peer-review` says. Record the results together, omitting unused options.

   ```sh
   peer-review record --completed <directory> ... --failed <reviewer> ...
   ```

   Use the directory each review printed, including for delegates. Count
   only completed reviews of this target. Report unavailable reviewers
   as failed. Run any new **Pending** replacements on this same commit
   and record those results too. Never retry a failed reviewer. If none
   remain active, ask the user how to proceed. An empty round cannot be clean.
3. Check each finding against the code and requirements. Combine duplicates,
   judge severity and decline false positives or disproportionate changes
   with a reason. Record unrelated issues as out of scope. Recheck recurring
   bugs and revisit declined findings when the relevant code or evidence changes.
4. Fix accepted issues, exercise each behavior change and commit. Record the
   round's reviewed commit, findings, reviewers, severities, decisions,
   reasons and fix commits in the ledger.

## When to stop

Run `peer-review record --extend` for a confirmed high-severity issue involving
security, permissions, authentication, data loss, state or concurrency. A
user-specified budget still holds.

Stop when no finding warrants another round. Usually a medium or high severity
fix deserves one and a low severity fix doesn't. Explain exceptions. If
needed and within budget, run `peer-review next` and repeat the round.
At the limit, finish accepted fixes and verify them even if another review
is unavailable. Record the last reviewed commit in the ledger.

## Verify the result

Run the project's verification process on the final commit. Save screenshots,
transcripts and command output with exit codes in
`.scratch/<branch>/proof/`.

Keep evidence checks out of the round counts. Use peer-review's custom
prompt with a fresh instance of the first active reviewer. Give it only
the original ticket or user request verbatim (or
`.scratch/<branch>/criteria.md` if neither exists), raw evidence paths
and this question:

> For each criterion, does the evidence show it working? Answer "shown",
> "not shown" or "shows a bug" and cite the file.

Gather missing proof and repeat the evidence check once. If you confirm a bug,
fix it, commit, run another round if budget remains and verify again.

## Report

Run `peer-review status` for the final counts and diff sizes. Summarize
the target, follow-up status, diff size before and after, each
round's commit and result, and why you stopped. For each reviewer, give the model,
tool and number of rounds they completed in this loop. Note failures and
replacements. List fixes, declines with reasons, out-of-scope issues, unresolved
findings, fixes made after the last review and each criterion's evidence verdict.
