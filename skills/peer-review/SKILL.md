---
name: peer-review
description: Use when the user asks for a peer review or a review by Codex, Claude, Grok, Cursor Grok or Gemini.
---

# Peer review

Run one independent review per selected reviewer. Only the main agent
decides which findings to accept and implements fixes. Standalone reviews
end with a report.

These rules apply to all reviewers. Include them in every custom prompt.

> Choose how to investigate. You may use subagents where the host permits.
> You and your subagents must keep the review read-only, return findings
> and evidence only to the caller, and never start another `peer-review`
> or `peer-review-loop`.

## Choose reviewers

Use only the reviewers the user names. Otherwise use `{{defaults.reviewers}}`
(`none` means an empty list). If the list is empty, report it and stop.

Read only the selected references. Use the user's model and effort when
specified, otherwise use the reference defaults.

- [Codex](references/codex.md) (`codex`)
- [Claude](references/claude.md) (`claude`)
- [Grok](references/grok.md) (`grok`)
- [Cursor Grok](references/cursor-grok.md) (`cursor-grok`)
- [Gemini](references/gemini.md) (`gemini` through Antigravity)

## Prepare the target

Record `git rev-parse HEAD` and `git status --short`. Identify the exact diff,
commit, plan or files requested. Exclude unrelated changes and review artifacts.
Use a custom prompt if a native command would review the wrong scope.

For each run, set `REVIEW_REPO` to the absolute repository path, `REVIEW_MODEL`
and `REVIEW_EFFORT` to the chosen settings, and `REVIEW_DIR` to a new absolute
directory under `.plans/scratch/`.

For custom prompts, write `$REVIEW_DIR/prompt.md` with the repository path,
instructions to work there, the exact command or paths to inspect and any
question or requirements the caller supplies. For blind reviews omit author
context.
Ask for concrete failures with file, line, impact and evidence, or an explicit
clean result. For plans, ask about feasibility and missing decisions.
For evidence checks, use the caller’s question and verdict format instead.

## Run and report

Start all selected reviewers in parallel. Wait for all before assessing
findings. Follow the host's delegation rules. Run CLI commands in resumable
sessions without a time limit. Keep the session IDs. Use completion
notifications when available, otherwise check with short waits. Investigate
suspected hangs through logs and process state. Silence alone proves nothing.

Check each exit status or delegate result and the reference's result checks.
Report failures and partial results separately. Never count an incomplete
review as clean, silently substitute a reviewer or weaken its sandbox.

Check Git status and HEAD again. Report unexpected changes and leave them alone.
Return findings with reviewer names, models, effort and any gaps. In a loop,
leave assessment to the main agent running the loop. For standalone reviews,
verify findings against the source, combine duplicates, and distinguish
confirmed problems from unresolved concerns and disagreements.
