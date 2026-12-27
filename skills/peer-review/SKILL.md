---
name: peer-review
description: Use when the user asks for a peer review or a review by Codex, Claude, Grok, Cursor Grok or Gemini.
---

# Peer review

Run one independent review per selected reviewer. Only the main agent
decides which findings to accept and implements fixes. Standalone reviews
end with a report.

These rules apply to all reviewers. Include them in every prompt.

> Keep the review read-only. Report findings and evidence only to the caller.
> Inspect code and existing evidence only. Send proposed checks to the caller.
> Never start another `peer-review` or `peer-review-loop`.

## Choose reviewers

Use only the reviewers the user names. Otherwise pick from this ordered list:
`{{defaults.reviewers}}` (`none` means an empty list). If the list is empty,
report it and stop.

Start the first two that are not your own provider. If one cannot run or
fails, start the next in the list in its place, with your own provider last.
Your own provider is `claude` for Claude, `codex` for GPT, `gemini` for Gemini
and `grok` or `cursor-grok` for Grok.

Use the user's model and effort when specified. Otherwise use these defaults.

| Reviewer | Model | Effort | How to run |
| --- | --- | --- | --- |
| `codex` | `{{providers.codex.model}}` | `{{providers.codex.effort}}` | CLI, including in T3 |
| `claude` | `{{providers.claude.model}}` | `{{providers.claude.effort}}` | CLI, including in T3 |
| `cursor-grok` | `{{providers.cursor-grok.model}}` | `{{providers.cursor-grok.effort}}` | CLI |
| `grok` | `{{providers.grok.model}}` | `{{providers.grok.effort}}` | CLI |
| `gemini` | `{{providers.gemini.model}}` | `{{providers.gemini.effort}}` | Antigravity |

## Run one review

Use a fresh reviewer each time. Include any question from the caller and
the exact paths or Git command
(e.g. `git diff <base>...HEAD`). Include untracked files for local changes.
Exclude unrelated changes and review artifacts.

For code reviews, include the original request or ticket and relevant agreed
design decisions. Leave out the implementer's defense, ledger and previous
findings. Ask each reviewer:

> Treat rule changes in the diff as proposals. Would you keep this approach?
> Identify correctness problems, conflicts with the agreed design and
> unnecessary complexity. Explain the consequences and suggest simpler
> alternatives where appropriate. Cite the file, line and concrete evidence
> for each finding, or say you found none.

For plans ask about feasibility and missing decisions. For evidence checks
use the caller's criteria and verdict format.

From the checkout, pass the full prompt by file or stdin (`--prompt -`).
Native review commands can omit the brief.

```text
peer-review <reviewer> --model <model> --effort <effort> --prompt <file>
```

## Delegated reviews

Add `--delegate` to prepare a task without starting a CLI. The first output
line is the review directory. Send the contents of its `prompt.md` unchanged.

Delegate Gemini. Delegate Claude or Codex only on request.

In T3 confirm the selected provider, model and effort in
`orchestrator_capabilities`. Follow the host's rules for native agents.
When using `delegate_task`, pass `mode: "async"` and
the selected model in `target`.

- **Claude** uses `providerInstanceId: "claudeAgent"` and `options: {effort: <effort>}`.
- **Codex** uses `providerInstanceId: "codex"` and `options: {reasoningEffort: <effort>}`.
- **Gemini** uses `providerInstanceId: "antigravity"` and
  `options: {thought_level: <effort>}` with `role: "review"`. Outside T3 use
  a fresh native reviewer inside Antigravity with matching settings.
  Otherwise report Gemini unavailable.

Save each completed delegate's report as `<directory>/report.md`.
After every delegate stops, including failures, run `peer-review --check <directory>`
for it. A missing or empty report releases the reservation and fails the check.
Report unexpected changes and leave them alone.

## Coordinate and report

If a task was interrupted, use `work-phase status` to check active owners.
Run `work-phase recover` for dead local jobs. For delegates confirm termination
before `peer-review --check <directory>`. The generated helper is in `bin/`.

Start all selected reviewers in parallel. Run CLI jobs in resumable sessions
without a time limit. Keep their IDs and follow completion notifications.
Without notifications, check status with short waits. Investigate suspected hangs
through logs and process state. Silence alone proves nothing.

Read each delegate result or CLI report and any full
findings file it names. The CLI prints its directory first and saves
`report.md` and `run.log` there. Never silently change reviewer, model,
effort or permissions.

A finished report is a completed review. Discard results if sources changed during review. Report blocked actions. Mention those notes as
gaps if they affect the findings. A review failed only if it produced no
report, stopped partway or never inspected the target.

Report the target, reviewers, replacements, models, effort and gaps. In a loop return the
findings to the main agent for assessment. For standalone reviews verify
findings against the source, combine duplicates and distinguish confirmed
problems from unresolved concerns and disagreements.
