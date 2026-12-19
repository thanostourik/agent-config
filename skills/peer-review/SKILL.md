---
name: peer-review
description: Use when the user asks for a peer review or a review by Codex, Claude, Grok, Cursor Grok or Gemini.
---

# Peer review

Run one independent review per selected reviewer. Only the main agent
decides which findings to accept and implements fixes. Standalone reviews
end with a report.

These rules apply to all reviewers. Include them in every custom prompt.

> Keep the review read-only. Report findings and evidence only to the caller.
> Never start another `peer-review` or `peer-review-loop`.

## Choose reviewers

For a standalone review run the following command. In a loop use the same
selection arguments with `peer-review start` instead, then use its pending
reviewers each round.

```sh
peer-review select --self <provider> --defaults '{{defaults.reviewers}}'
```

Use `codex` for GPT, `claude` for Claude, `gemini` for Gemini and `grok` for
either Grok tool. The command picks the first two reviewers from other
providers. Your own provider comes last for replacements. With an empty
list (`none`) or no eligible reviewer, report that and stop.

When the user names reviewers, replace both selection arguments with
`--only <reviewer> ...`. Those reviewers have no replacements.

Use the user's model and effort when specified. Otherwise use these defaults.

| Reviewer | Model | Effort | How to run |
| --- | --- | --- | --- |
| `codex` | `{{providers.codex.model}}` | `{{providers.codex.effort}}` | CLI by default |
| `claude` | `{{providers.claude.model}}` | `{{providers.claude.effort}}` | CLI by default |
| `cursor-grok` | `{{providers.cursor-grok.model}}` | `{{providers.cursor-grok.effort}}` | CLI with a custom prompt |
| `grok` | `{{providers.grok.model}}` | `{{providers.grok.effort}}` | T3 for native reviews, CLI otherwise |
| `gemini` | `{{providers.gemini.model}}` | `{{providers.gemini.effort}}` | Antigravity with a custom prompt |

## Run one review

From the checkout, pass the selected settings and one target.

```text
peer-review <reviewer> --model <model> --effort <effort> <target>
```

Exclude unrelated changes and review artifacts.

- `--uncommitted` for all local changes.
- `--base <base>` for the current branch's commits against its base.
- `--commit <sha>` for a single commit.
- `--prompt <file>` or `--prompt -` (stdin) for plans, selected files, questions
  or any scope the native command cannot cover.

For a custom prompt, give the exact paths or Git command, such as
`git diff <base>...HEAD`, and the caller's question. Keep blind reviews free
of author context. Ask for concrete failures with file, line, impact and
evidence, or an explicit clean result. For plans ask about feasibility and
missing decisions. For evidence checks use the caller's verdict format.

## Delegated reviews

Add `--delegate` to prepare a task without starting a CLI. The first output
line is the review directory. Send the contents of its `prompt.md` unchanged.

For Claude and Codex, use `--delegate --prompt <file>` or `--delegate --prompt -`
when the user requests delegation or the host requires it. Use a fresh
reviewer with the selected model and effort.

In T3 confirm the selected provider, model and effort in
`orchestrator_capabilities`. Follow the host's rules for native agents.
When using `delegate_task`, pass `mode: "async"` and
the selected model in `target`.

- **Claude** uses `providerInstanceId: "claudeAgent"` and `options: {effort: <effort>}`.
- **Codex** uses `providerInstanceId: "codex"` and `options: {reasoningEffort: <effort>}`.
- **Grok** uses `providerInstanceId: "grok"` and `options: {reasoningEffort: <effort>}`.
  Omit `role` so the slash command stays first. Fall back to the CLI only if
  the host permits it. Use a CLI prompt for commits and non-default bases.
- **Gemini** uses `providerInstanceId: "antigravity"` and
  `options: {thought_level: <effort>}` with `role: "review"`. Outside T3 use
  a fresh native reviewer inside Antigravity with matching settings.
  Otherwise report Gemini unavailable.

After each delegate finishes run `peer-review --check <directory>`.
Report unexpected changes and leave them alone.

## Coordinate and report

Start all selected reviewers in parallel. Run CLI jobs in resumable sessions
without a time limit. Keep their IDs and follow completion notifications.
Without notifications, check status with short waits. Investigate suspected hangs
through logs and process state. Silence alone proves nothing.

Read each delegate result or CLI report and any full
findings file it names. The CLI prints its directory first and saves
`report.md` and `run.log` there. Never silently change reviewer, model,
effort or permissions.

A finished report is a completed review. Use its findings even if the script
lists blocked actions or says the Git state changed. Mention those notes as
gaps if they affect the findings. A review failed only if it produced no
report, stopped partway or never inspected the target.

In a standalone review, rerun `select` with the same arguments plus
`--failed <reviewer> ...` listing all failures in order, including unavailable
reviewers. Start only new names. In a loop, return the completed review
directories and failed names to the main agent for `peer-review record`.

Report the target, reviewers, replacements, models, effort and gaps. In a loop return the
findings to the main agent for assessment. For standalone reviews verify
findings against the source, combine duplicates and distinguish confirmed
problems from unresolved concerns and disagreements.
