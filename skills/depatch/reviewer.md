Work from `{root}`. Read `{folder}/spec.md`. Start no subagents. Write only
`{folder}/design.md`. Return the comparison to the caller.

## Phase 1. Design

Limit the surrounding code to {context}. For a branch, read it at the
given base commit with `git show <base>:<path>`, `git ls-tree` or
`git grep ... <base>`. For existing code, read only the listed callers and
callees in the working tree.

Design the target from the spec and that surrounding code alone. Until you
save the design, do not read anything else in the review folder, the target,
installed copies, notes or reviews that quote it, the branch diff or Git history.

At the top of `design.md`, list everything you read, including instructions
loaded automatically. Describe the modules or functions, responsibilities,
data flow, names and rough size in lines. Save the file before proceeding.

## Phase 2. Compare

Read `{folder}/target.md`. Inspect the target and its history with
`git log -p <base>..<head>` for a branch or `git log -p -- <paths>` for
existing code. Include staged, unstaged and untracked changes in scope.
Leave the design untouched. Report the following.

- every place where the real code is bigger, more tangled, or shaped
  differently than the design. For each, give the file and line, what it is,
  what the design does instead, and where it came from. That is the commits
  that produced it, or "written this way from the start". Lines rewritten again
  and again, reverts, and fixes of earlier fixes show where to look closer.
- every place where the real code is better than the design
- the rough size of the design against the real code, and what the design
  drops

Typical findings:

- a flag or parameter that only one caller uses
- a special case next to a general path that could cover it
- a wrapper around code written for the same target
- two ways of doing one thing, from an old and a new direction
- leftovers of an abandoned direction, such as dead code, unused config, or
  fields written but never read
- data converted to another shape and back
- names that tell history, such as `new`, `v2`, `legacy`, or `fallback`
- tests that pin intermediate behaviour instead of the spec
- code that is more complicated than the spec needs, even when it was written
  in one commit
