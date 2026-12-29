---
name: peer-review
description: Use when the user asks for a peer review or a review by Codex, Claude, Grok, Cursor Grok or Gemini.
---

# Peer review

Run fresh, independent reviewers in parallel. Only the main agent decides
what to fix. Standalone reviews end with a report.

## Choose reviewers

Use the reviewers the user names. Otherwise take the first two outside your
provider from `{{defaults.reviewers}}` (`none` means empty, report and stop).
Replace failed defaults with the next available reviewer, your own provider
last. Both Grok entries count as Grok.

User choices override these defaults.

| Reviewer | Model | Effort | How to run |
| --- | --- | --- | --- |
| `codex` | `{{providers.codex.model}}` | `{{providers.codex.effort}}` | CLI |
| `claude` | `{{providers.claude.model}}` | `{{providers.claude.effort}}` | CLI |
| `cursor-grok` | `{{providers.cursor-grok.model}}` | `{{providers.cursor-grok.effort}}` | CLI |
| `grok` | `{{providers.grok.model}}` | `{{providers.grok.effort}}` | T3 when available, CLI otherwise |
| `gemini` | `{{providers.gemini.model}}` | `{{providers.gemini.effort}}` | Antigravity |

## Run one review

Include the exact target, the caller's question and read-only instructions.
For uncommitted changes, include untracked files.
Reviewers inspect code and existing evidence, leaving checks, edits and
further delegation to the caller.

For code, share the original request or ticket and agreed design decisions.
Omit the implementer's defense, ledger and prior findings. Ask:

> Would you keep this approach given the requirements? Treat rule changes
> in the diff as proposals. Explain any bugs, design conflicts or unnecessary
> complexity with concrete evidence and suggest simpler alternatives where useful.

For plans, consider feasibility and missing decisions. For evidence checks,
use the caller's verdict format.

Pass the full prompt from the checkout by file or stdin (`--prompt -`).

```text
peer-review <reviewer> --model <model> --effort <effort> --prompt <file>
```

## Delegated reviews

Add `--delegate` for Gemini, Grok in T3, or Claude and Codex on request.
Send the generated `prompt.md` unchanged. In T3 check `orchestrator_capabilities`
and use `delegate_task` with `mode: "async"` and the selected model in `target`.

- **Claude** uses `providerInstanceId: "claudeAgent"` and `options: {effort: <effort>}`.
- **Codex** uses `providerInstanceId: "codex"` and `options: {reasoningEffort: <effort>}`.
- **Grok** uses `providerInstanceId: "grok"` and `options: {reasoningEffort: <effort>}`.
- **Gemini** uses `providerInstanceId: "antigravity"` and
  `options: {thought_level: <effort>}` with `role: "review"`. Outside T3 use
  a native Antigravity reviewer with matching settings or report it unavailable.

The first output line gives the review directory. Save the delegate's result
as `report.md` there. Once the delegate stops, always run
`peer-review --check <directory>` to release the reservation, even on failure.

## Coordinate and report

Run CLI jobs in resumable sessions without timeouts. Wait for completion.
After interruptions use `work-phase status` and `work-phase recover` for dead
local jobs. Never silently change reviewers, settings or permissions.

Read the full reports. A missing, incomplete or off-target review failed.
Discard results if sources changed. Report unexpected changes without
reverting them. Include the target, reviewers, replacements, settings and gaps.

In a loop return findings to the main agent. Standalone, check findings
against the source, combine duplicates and separate confirmed problems
from open concerns and disagreements.
