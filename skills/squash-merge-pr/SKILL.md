---
name: squash-merge-pr
description: Use only when the user explicitly invokes squash-merge-pr.
disable-model-invocation: true
---

# Squash merge PRs

Merge **every open PR of this thread**, or only the PRs the user named.

Run only when the user explicitly invokes this skill. A general request to
merge a PR does not invoke it. Invoking it authorizes all of the following for
each of those PRs, without asking again: rebasing and force-pushing its branch
and its stack when the base moved, resolving conflicts, the squash merge into
its base branch, updating the local copy of that base branch, pointing open
PRs based on its branch at that base, and deleting its local and remote
branches. It also authorizes removing the thread's worktrees at the end.

## 1. List the PRs

When the user named no PR, take all open PRs of this thread, in every
repository: the ones your tool for this shows (`list_thread_pull_requests` in
T3 Code) and any others that this conversation opened or took over. The
current checkout belongs to one of them, but that does not limit you to it.
When there are none, take the PR of the current branch.

Put them in order: a stack from the bottom up, and a PR that another one needs
before that one. When one must be deployed before the next, still merge both,
and report the deploy order at the end.

## 2. Merge them one at a time

Run the script from the checkout of each PR's branch. `git worktree list`
shows which checkout that is. When no checkout has the branch, switch to it in
one of the thread's worktrees of that repository, or add a worktree.

```sh
~/.local/bin/squash-merge-pr
```

Allow it 10 minutes. It does every git and gh step and every check. Do not run
those steps yourself. Its exit code says what to do next:

- **0, merged:** go on with the next PR. If the script printed a follow-up
  command for a PR you are about to merge, run that command in its checkout
  first. Do not run the ones for other PRs.
- **11, the checks are still running:** wait for them the way your tool
  watches PRs, or with `gh pr checks <url> --watch` when it has none. When
  they pass, run the command that the script printed, from the same checkout.
- **10, the rebase has conflicts:** nothing is merged yet. Resolve them in
  that checkout as the `modernize` skill says, up to its push. Wait for the
  checks as above, then run the script again.
- **Anything else, checks that fail, or a conflict that `modernize` says to
  ask about:** note the output, which also says whether the PR was merged. Do
  not retry, work around it, or finish the remaining steps by hand. Go on with
  the PRs that do not need this one.

Do not stop to ask or to report between PRs.

## 3. Remove the worktrees

When no PR of this thread is open any more, remove all worktrees of this
thread, in every repository: the one it runs in and each one it added. When
some PR is still open, keep them all.

```sh
cd ~ && ~/.local/bin/squash-merge-pr --remove-worktrees <worktree> [<worktree> ...]
```

Allow it 10 minutes: it may wait for background tests. The `cd ~` keeps the
shell out of a removed worktree. Worktrees with unsaved work stay. Run later
commands from another directory.

## 4. Report

For each PR, give the link and the merge commit, or why it stopped.
Name each file that conflicted and what you did in it. Say which worktrees
were removed or kept, and list the follow-up commands you did not run.
