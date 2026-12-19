---
name: catch-up
description: Use only when the user explicitly invokes catch-up to resume a thread, refresh its branches and report what remains.
disable-model-invocation: true
---

# Catch up

Run only when the user invokes this skill. A status question alone grants
no permission to change anything. Invocation authorizes rebasing and pushing
this thread's own work, including straightforward conflict resolution.
If the user names specific PRs, limit updates to those PRs. For "report
only", skip the refresh and give the briefing without changing any work.
Never merge, post comments or change issues as part of catch-up.

## Recover the goal

Read the thread for the original problem, decisions, later corrections and
unfinished commitments. Keep optional suggestions separate. For a discussion
without code, go straight to the briefing.

Find the work across repositories and related fan-out threads. In T3 Code,
read the relevant threads and follow every page of `list_thread_pull_requests`.
Include PRs mentioned in the conversation even if unlinked. Check live PRs,
issues, dependencies, reviews and CI. Treat work in other threads as context
unless the user includes it. Leave other people's branches alone.

Use each open PR's actual base. For a thread branch without a PR, confirm
its intended base first. Fetch the base, default branch and any published
branch from origin. Check what actually reached the default branch, including
squash merges and replacement PRs. A merge into an intermediate branch
may still need a final merge.

Run the `catch-up` executable beside this skill in each repository, once
per branch or unmerged stack layer. Pass branch names without `origin/`.
Omit `--branch` for the current branch.

```sh
<skill>/catch-up inspect --base <base> --branch <branch>
```

Keep each printed recheck command. The helper reads local and fetched
refs. It reports worktree changes, commit counts and overlapping paths.
Check who owns any unpublished work. Preserve dirty worktrees and
unpublished user commits. Skip updates outside the user's scope.

## Decide before pushing

Compare incoming changes since divergence with the behavior the work relies
on, including callers, contracts and data assumptions. Judge the impact even
when Git can combine the changes cleanly. Assess a whole stack together
because `modernize` updates every unmerged layer.

- **Reconsider** if the base changes the agreed behavior or the implementation
  now needs a design decision. Leave affected branches and dependents alone.
  Explain what changed, recommend the smallest adjustment and ask the user.
- **Offer to drop** only when you can show why the work is obsolete and
  account for every unique change. An overlapping open PR alone is weak
  evidence. Name the PRs or branches and exactly what you propose to close,
  delete, stop and settle. Wait for explicit approval.
- **Continue** with independent work that still fits. Skip completed work
  and branches already current. If evidence is missing, report the gap
  before taking any action that depends on it.

## Refresh the work

1. Rehearse the inspected commits in a temporary detached worktree with
   `git rebase --no-update-refs`, bottom up for a stack. Resolve
   only conflicts where both sides' intent is clear. Check `git range-diff`
   and run focused project verification on the result. If behavior changes,
   follow **Reconsider**. Stop before pushing if checks reveal a regression
   or you can't verify the result. Record the output of
   `git rev-parse 'HEAD^{tree}'` in each verified worktree. Remove the temporary
   worktree even on failure.
2. Immediately before updating, run each saved recheck command for the
   branch or stack. This checks live refs on origin as well as local state.
   Stop on failure and reassess. Use `modernize` once per branch or stack with
   the inspected base and branch. It pushes immediately with lease protection,
   so reproduce only the verified resolutions. Respect its stop conditions.
3. Run `<skill>/catch-up published --branch <branch> <verified-tree>` for
   each updated branch. Stop and report any failure. Refresh CI and review
   status for the new heads.

## Brief the user

Lead with one recommended next step or decision. In about 15 seconds of
reading, recap the goal, what was agreed, what landed and what remains.
Link relevant PRs or issues. Say what you rebased, verified or skipped,
which checks or reviews still apply, and what actually blocks progress.
Include any drop offer or design question here.

## After the user accepts a drop

"Drop it" approves only the specific offer above. Clarify an ambiguous
target. Respect any limits the user adds.

1. Recheck the evidence, ownership, PR state, branch tips, worktrees and
   dependents before closing anything. Stop if anything material changed,
   another PR depends on the branch, or cleanup risks uncommitted, unpushed
   or shared work.
2. Close only the approved open PRs without commenting. Confirm closure and
   stop watching them. Stop only resources this thread started, using their
   recorded identities.
3. From outside the worktree, remove only the approved clean, dedicated
   worktree without force. Delete the approved remote branch with a lease
   against its confirmed SHA, then its unchanged local branch. Never remove
   the main checkout, a default branch or another thread's work.
4. On failure, stop and report what succeeded and what remains. Settle in
   T3 Code only if the offer included it, cleanup succeeded and the whole
   thread has no outstanding work. Give a short receipt.
