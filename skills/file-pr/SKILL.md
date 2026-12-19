---
name: file-pr
description: Use when creating or updating a pull request.
metadata:
  harness: "claude-code, codex, grok, opencode, cursor, gemini"
---

# File PR

## Inspect the branch

Check for an existing PR and its base using the host's PR tools. Use the
`file-pr` executable beside this skill from the checkout. It only reads data.

Run `stack=$(gh stack view --json)`. If it reports that this branch is
outside a stack, use the existing PR's base or the intended base. For any
other error, confirm stack membership before filing.

- In a stack, run `<skill>/file-pr context --stack "$stack"` to find the
  layer below this one.
- Otherwise run `<skill>/file-pr context --base origin/<base>`. Omit
  `--base` to use `origin/HEAD`.

Check the commit list and diff summary. Read the full local diff against
the printed base to make sure it matches the goal.

## Title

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
<Summarize the outcome in one short sentence.>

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

**Verification** gets exactly one short line for the entire section.
State the main result and any important gap. Don't list individual checks
or reproduction steps. When results change, replace the line in place.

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

Include `Reviewed by` only for completed reviews in loops on this branch.
Use the totals by reviewer and model from `context`. Include earlier rounds
recorded only in loop reports. If only Claude reviews a follow-up, increase
only Claude's count.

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

## Check and file

Pass the proposed description on stdin before filing or updating.
Keep any draft file under `.scratch/`.

```sh
<skill>/file-pr check --title "$title" < "$draft"
```

- Add `--issue <key>` for an issue supplied separately. The helper infers
  the key from a branch such as `fix/ISSUE-123-short-name`.
- Add `--custom` for a user format, repository template or existing layout
  to keep. This skips only the default section checks.
- The default expects no attribution. When the rules above call for it,
  add `--attribution filed`, `reviewed` or `both` for the expected lines.
  Check the names and counts against the reports.

Fix any errors. Explicit user instructions take precedence. Push new
commits and update an existing PR in place. Open a new PR as a draft.
For missing stack layers use only `gh stack submit --auto` so GitHub links the
drafts to the correct bases. Set each title and description with the host's
PR tools or `gh pr edit`. Return the PR link.
