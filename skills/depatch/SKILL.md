---
name: depatch
description: Use when the user asks for "depatch" or "depatchify".
---

# depatch

Code built over many rounds of fixes and changes of direction often reads like
patches piled on patches. You check whether that happened and describe how the
code would look if it had been written once, with the final requirements known
from the start.

Do not edit project files, commit, or delete anything. This skill only writes
notes under `.scratch/`. The redesign is a suggestion, and the user decides
later whether to do it.

## Target

The target is whatever the user points at, whether a module, a folder, or a
feature, however old. Otherwise it is the current branch's changes against the
PR's base branch, or `origin/main` when there is no PR. Include uncommitted
changes in the working tree if there are any.

If the target is too big to report on clearly, such as a whole repository,
propose a split into parts and ask which one to start with.

## 1. Spec

Write what the target does today, as behaviours a user or caller can observe,
not as code. For example, "`--check` exits 1 when the state file is out of
date". Take them from:

- for a branch, the conversation, the plan this branch added in `.plans/`, the
  PR description, the tests, and the diff
- for existing code, the code, its tests and docs, and its git history with the
  PRs and issues it links

Write each behaviour as an outcome, not the mechanism behind it. Say "parallel
starts show one password dialog", not "takes a `flock` on `agent.lock`". A
mechanism in the spec leaks today's design to the reviewer.

Mark behaviours that look accidental, such as a quirk callers may rely on, as
open questions. Do not silently keep or drop them.

Save the spec to `.scratch/depatch/<slug>/spec.md`, where `<slug>` is the branch
name (for a branch) or target name (for existing code), with `/` replaced by `-`.

## 2. Blind review

A reviewer who never saw the target's code, its history, or this conversation
designs the target from scratch, and then compares that design with the real
code. You wrote or discussed the target, so you do not compare.

Start one fresh subagent for this. In T3 Code use `delegate_task` with
`mode: "async"`. Otherwise use the tool's own subagent. Use provider
`{{defaults.provider}}`, model `{{defaults.model}}` and effort `{{defaults.effort}}`
unless the user chose others. `inherit` means the current session's. When the user
names only a provider, such as `depatch with claude`, use its model and effort below.
If that choice is unavailable, say so and ask before switching.

| Provider | Model | Effort |
| --- | --- | --- |
| `claude` | `{{providers.claude.model}}` | `{{providers.claude.effort}}` |
| `codex` | `{{providers.codex.model}}` | `{{providers.codex.effort}}` |
| `gemini` | `{{providers.gemini.model}}` | `{{providers.gemini.effort}}` |
| `grok` | `{{providers.grok.model}}` | `{{providers.grok.effort}}` |
| `cursor-grok` | `{{providers.cursor-grok.model}}` | `{{providers.cursor-grok.effort}}` |

Save the comparison target in `target.md` beside the spec. For a branch,
record the merge base and head commits and any uncommitted changes to
include. For existing code, list the target paths.

Send only the [reviewer brief](reviewer.md) to the fresh reviewer, without
conversation history. Fill in the repository root, the spec folder and
the surrounding code the reviewer may read. For a branch, give the merge
base commit. For existing code, list only callers and callees. Describe
external dependencies by what they offer. Leave target details in
`target.md` until the reviewer saves the design.

In managed analysis reserve the reviewer with `work-phase acquire delegate depatch`
before dispatch. Run `work-phase release depatch` only after confirmed completion
or a failed launch.
Wait for the reviewer. Do not cancel it, and do not design or compare
yourself when a subagent is available.

If no subagent is available, write the design yourself from the spec alone
before you look at the target's code again, then compare. Say in the verdict
that the review is not blind. Say the same when the reviewer's list shows it
had read the target, or a text that describes how the target is built.

## 3. Check

Save the reviewer's report to `findings.md` in the spec's folder, word for
word.

The reviewer does not know the conversation, so it cannot tell a decision
from an accident. Check each finding against the code and against what the
user decided in the conversation, the plan, the PR, or the issue. Drop a
finding only when:

- the code does not show what the finding says, or
- the user asked for this shape or chose it

When you drop any findings, write each dropped finding and its reason to
`dropped.md` in the spec's folder. Liking today's code better is not a reason
to drop a finding.

## Report

1. **Verdict.** Clean, some patching, or a pile of patches, in one line.
2. **Findings.** Most important first, one line each with file and line, what it
   is, where it came from, and what the written-once version does instead. For
   example, "`sync:412` has `--force` passed only by the tests (added in
   `a1b2c3d`). Written once, the tests call `install()` directly."
3. **Redesign.** Rough size against today's code, what it drops, and anything
   the real code already does better than the design so a redesign keeps it.
   For existing code, add a safe order of steps where each step leaves the code
   working.
4. **Open questions.** Only the ones the user must answer.

Then link `spec.md`, `design.md`, `findings.md`, and `dropped.md` (when
created), and give the number of dropped findings. Do not repeat what those
files say.

End by asking whether the user wants the redesign. Do not start it yourself.
