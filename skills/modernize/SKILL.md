---
name: modernize
description: Use when the user asks to rebase a branch onto another, by default the current branch onto its PR's base branch.
---

# Modernize

Bring a branch up to date with its base by rebasing it, then push it. A script
does every git and gh step and every check:

```sh
~/.local/bin/modernize
```

It rebases the current branch onto its PR's base branch, or `main` without a
PR. When the user names others, pass them: "rebase feature/x onto develop" is
`~/.local/bin/modernize --base develop feature/x`. A branch in a GitHub stack
is rebased together with its stack.

- **Exit code 0:** the branch is rebased and pushed.
- **Exit code 10:** there are conflicts. Resolve them as described below.
- **Any other exit code:** report the output and stop. Do not work around it
  or finish the steps by hand. Never stash or commit the user's work to get
  past a check.

## Conflicts

For each conflicting file, find out what each side was trying to do and keep
both. If the reason for a change on the base is not obvious, read the commit
that made it. Taking one side whole is fine only when the other side is truly
obsolete. If the two sides disagree about how the code should behave and you
cannot tell which one is right, stop and ask instead of guessing.

`git add` the files, then carry on. The script rebases the remaining commits
and pushes, or exits with 10 again at the next conflict:

```sh
~/.local/bin/modernize --continue
```

Finish by telling the user how it went: a clean rebase, or which files
conflicted and what you did in each one.
