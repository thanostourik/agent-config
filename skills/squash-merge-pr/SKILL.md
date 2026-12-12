---
name: squash-merge-pr
description: Use only when the user explicitly invokes squash-merge-pr.
disable-model-invocation: true
---

# Squash merge PRs

Merge **every open PR in this thread across all repositories**. Only limit
the merge to specific PRs if the user names them in this invocation.

Run only when the user explicitly invokes this skill. A general request to
merge a PR does not count.

Invocation authorizes you to do the following without further confirmation:

- Rebase and force-push a branch and its stack when the base moves.
- Resolve conflicts.
- Squash-merge each selected PR and update its local base branch.
- Point open PRs based on the merged branch at its base branch.
- Delete the merged branch locally and on the remote.
- Remove the thread's worktrees when no PR in the thread remains open.

## 1. Find and order the thread's PRs

In T3 Code, call `list_thread_pull_requests` and follow `nextCursor` until
you have every page. In other tools, use the thread's PR list if available.
Include any PRs you opened or took over in this conversation, even if they
aren't linked. Check which PRs are still open. Keep the full list for cleanup.

The current checkout does not limit the merge. Fall back to the current
branch's PR only if you found no open thread PRs and the invocation names none.

Merge stacks from the bottom up, using T3 Code's stack order when available.
Merge dependencies first, even across repositories. If only deployment
order matters, merge both and report which to deploy first.

## 2. Merge one PR at a time

Repeat this step for every selected PR in order. The script handles one PR
per run and calls `modernize` when your branch needs a rebase.

Find the checkout of each PR's branch with `git worktree list`. If the branch
isn't checked out, switch to it in one of the thread's worktrees for that
repository or add a worktree.

In that checkout, run any follow-up command printed for this PR by an earlier
merge. If it succeeds or there was no follow-up, run:

```sh
~/.local/bin/squash-merge-pr
```

Allow 10 minutes per run. Leave the merge steps and checks to the script.
Run only the manual steps described here or printed for a selected PR.

| Exit code | Meaning | Next step |
| --- | --- | --- |
| `0` | Merged | Save any follow-up commands and move to the next PR. |
| `10` | Rebase conflicts | Follow the conflict instructions in `modernize` through the push, then run the printed command in the same checkout. |
| `11` | Checks pending | Wait for checks. If they pass, run the printed command in the same checkout. |
| Other | Stopped | Record the error and merge status. |

Use your tool's PR watcher when available. Otherwise, run
`gh pr checks <url> --watch`.

Stop work on the PR for any other exit code, failed checks, a failed
follow-up command, or a conflict that needs user input. If the script reports
an unknown merge status, check the PR on GitHub. A failure after the merge
means the PR merged but some steps remain unfinished.

Do not retry, bypass a check, or finish the remaining steps by hand. Skip
PRs that depend on the stopped PR and continue with independent ones.
Save questions and progress reports for the final report.

## 3. Remove the worktrees

Recheck all PRs in the thread, including any the user left out of the merge.
If any are still open or you cannot confirm their status, keep all worktrees.
Otherwise, remove the thread's original worktree and every worktree it
created across all repositories.

```sh
cd ~ && ~/.local/bin/squash-merge-pr --remove-worktrees <worktree> [<worktree> ...]
```

Allow 10 minutes for background tests to finish. The script keeps worktrees
with uncommitted or unpushed work. Run later commands outside the removed
worktrees.

## 4. Report

- Link each selected PR. Give the merge commit and any unfinished steps,
  or explain why the PR stopped, was skipped, or has an unknown merge status.
- Name each conflicting file, what you resolved, and any decision still needed.
- List worktrees removed or kept and any follow-up commands you did not run.
- Give the deployment order when it matters.
