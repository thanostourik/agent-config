---
name: squash-merge-pr
description: Use only when the user explicitly invokes squash-merge-pr.
disable-model-invocation: true
---

# Squash merge PR

Run only when the user explicitly invokes this skill. A general request to
merge a PR does not invoke it. Invoking it authorizes, without asking again:
rebasing and force-pushing the PR's branch and its stack with the `modernize`
skill when the base moved, the squash merge into the PR's base branch, updating
the local copy of that base branch, pointing open PRs based on this PR's branch
at that base, and deleting this PR's local and remote branches. When the
checkout is a linked git worktree, it also authorizes removing that worktree,
and the same thread's worktrees of the project's other repositories.

First, if you have a tool that lists the PRs of this thread
(`list_thread_pull_requests` in T3 Code), check whether any other one is open.
If so, add `--keep-worktree` to the command: the worktrees go with the last PR.

Run the script from the PR's branch checkout with this exact command. Add the PR
number or URL after the script name only if the user gave one. The script does
every git and gh step and every check. Do not run those steps yourself.

```sh
~/.local/bin/squash-merge-pr; rc=$?; cd ~; (exit "$rc")
```

Allow it 10 minutes: it may wait for background tests before it removes a
worktree. The `cd ~` keeps the shell out of a removed worktree. Without it, some tools
report a failure after the script has succeeded. The `(exit "$rc")` keeps the
script's exit code. Run later commands from another directory, except the ones
below that need the PR's branch checkout.

## Exit code 0: merged

Report the PR link, the merge result, the base branch update, the branch
cleanup result, and which worktrees were removed or kept, from its output.
Also report every follow-up command it printed for the PRs that were based on
this one. Do not run them: they rewrite other branches.

## Exit code 11: the checks are still running

Wait for the PR's checks the way your tool watches PRs, or with
`gh pr checks <url> --watch` when it has none. When they pass, go back to the
PR's branch checkout and run the same command with the arguments the script
printed. When they fail, report that and stop.

## Exit code 10: the rebase has conflicts

Nothing is merged. In the PR's branch checkout, resolve the conflicts as the
`modernize` skill says, up to its push. Wait for the checks as above, but do
not run this script again. Report each file that conflicted, what you did in
it, and whether the checks pass, then stop: the user looks at the result before
it is merged, and invokes this skill again.

## Any other exit code

Report the output (the step it stopped at and whether the PR was merged) and
stop. Do not retry, work around it, or finish the remaining steps by hand.
