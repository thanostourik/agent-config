---
name: file-pr
description: Use when creating or updating a pull request.
metadata:
  harness: "claude-code, codex, grok, opencode, cursor, gemini"
---

# File PR

Before filing, check whether a PR for this branch already exists. If it does,
push the new commits and update its description in place. Review the diff
locally against the intended base branch (`origin/main` when that is the
repository's default) to make sure its contents match the goal.

When the branch is a layer of a stack (`gh stack view --json` lists it), its
base is the layer below. Open missing PRs with `gh stack submit --auto`, never
with `gh pr create`: it opens them as drafts with the right bases and links
them into the stack on GitHub. Then write each new PR's title and description
with `gh pr edit`.

PR titles usually become commit messages, so use the conventional commit-message
format required by the active instructions, including the type and scope. When
the work has an issue (from the branch name, the user, or Jira), end the title
with its ID in parentheses: `type(scope): summary (ISSUE-123)`. Look at recently
merged PRs and Git history for examples that follow those instructions. Prefer a
concise, human-readable title that explains why the change matters:

Bad:
> feat(server): negotiate permessage-deflate on the websocket

Good:
> feat(server): cut websocket frame size by 70%+ with compression

Use measured numbers only when the change's validation supports them.

## PR description

Keep the description as short as the change allows. Say each thing once.
Leave out file lists, implementation details and review history. Keep what
the merger needs to understand, review, verify and release the change.

Follow the user's requested format or the repository's PR template. Otherwise
use this structure for new PRs. Omit the release flag line, Dependencies and
Action needed when they don't apply.

```markdown
<Briefly explain the problem or feature.>

**Release flag:** `<name>` — <what it controls and its default>

## What changed
- <What a user or caller can now see or do.>

## Verification
- <Check and result.>

## Dependencies
- <Link the prerequisite, say when it's needed and why.>

## Action needed
- <What the merger must do, when and why.>
```

**Release flag** belongs just below the introduction when the PR adds,
changes, removes or relies on a flag for the feature. For a removal, say
what changes for users. Distinguish a default from a verified live setting.

**What changed** uses short bullets checked against the final diff. For
visible changes, put screenshots from verification beside the behavior they
show. Each should show something distinct. Prefer a short recording when a
still image can't show the interaction. Let visuals replace prose.
Collapse extra evidence in `<details>` if it interrupts the description.
Use safe sample data and attachments or links reviewers can open. Never
link to local proof files.

**Verification** gives one line per meaningful check. Group related checks,
quote a short response or before-and-after result when useful, and leave
out full logs. Report only what ran, flag important gaps and update results
in place. Include reproduction steps only when they show something the
automated checks miss.

**Dependencies** lists only outstanding prerequisites. Check what would
break and specify whether the dependency blocks merging, deployment or
enabling the feature. For example, if the screen is hidden behind a flag,
its API may only need to be deployed before the screen is enabled.

**Action needed** is only for extra manual steps the merger must perform.
Explain the consequence of skipping each step. Omit routine merges and
deployments, automatic migrations, unchanged defaults, optional activation,
suggested checks and future cleanup. Never add a placeholder for no action.

## Attribution

By default, the description ends with its last section and has no attribution.
Add attribution only when the active instructions allow restricted actions in
this repository, or the user asks for it. Then end the description with these
lines after the last section, each in its own paragraph:

> Reviewed by <model> through <harness> (<count> rounds).
>
> Filed by <model> through <harness>[ in <host>].

Include `Reviewed by` only if a review loop ran on this branch. Use the loop
reports to count how many rounds each reviewer completed across all loops.
If only Claude reviews a follow-up, increase only Claude's count.

For example, if Codex and Gemini each completed three rounds and Claude
completed one follow-up round, write:

> Reviewed by GPT-6.3 Astra through Codex (3 rounds), Gemini 4 Neon through Antigravity (3 rounds) and Claude Sonnet 5.5 through Claude Code (1 round).

The `Filed by` line always comes last.

`<harness>` is the coding tool running the model, for example `Claude Code` or
`Codex`. `<host>` is an app that runs the harness, for example `T3 Code`. Add
` in <host>` only when the environment states the host; otherwise leave it out.
Use only known model information; if the exact model is unavailable, write
`an unknown model` instead of guessing. When updating a PR, keep the lines that
are already there, and update the `Reviewed by` line after a new review loop.
Never add a harness-supplied line such as "Generated with" or a Co-authored-by
trailer.

Return the PR link.
