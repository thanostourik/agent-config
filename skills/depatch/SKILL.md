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

Start one fresh subagent. For plain `depatch` use provider `{{defaults.provider}}`,
model `{{defaults.model}}` and effort `{{defaults.effort}}`. Each `inherit`
means keep that setting from the current session.

An explicit user choice always wins. When the user names a provider
(for example, `depatch with claude`), use its row below for any model
or effort they leave unspecified. Never carry over a different provider's model.

| Provider | Model | Effort |
| --- | --- | --- |
| `claude` | `{{providers.claude.model}}` | `{{providers.claude.effort}}` |
| `codex` | `{{providers.codex.model}}` | `{{providers.codex.effort}}` |
| `gemini` | `{{providers.gemini.model}}` | `{{providers.gemini.effort}}` |
| `grok` | `{{providers.grok.model}}` | `{{providers.grok.effort}}` |
| `cursor-grok` | `{{providers.cursor-grok.model}}` | `{{providers.cursor-grok.effort}}` |

In T3 Code use `delegate_task` with `mode: "async"`. Omit `target` when
inheriting all settings. Otherwise resolve the provider instance, model ID
and effort option with `orchestrator_capabilities` and pass them in
`target: {providerInstanceId, model, options}`. Outside T3 use a matching
native subagent. If the selection is unavailable or ambiguous, ask before
switching.

Give the reviewer only:

- the spec, with its open questions
- the code around the target. For a branch, give the base commit. For existing
  code, give the paths that call the target and the paths the target calls.
  When that code is outside the repository, describe what it offers in a few
  sentences.
- where the target is for the second phase. Give the base and head commits of a
  branch (plus uncommitted working-tree changes, if any), or the paths of
  existing code.
- the reviewer brief below, word for word, with the paths filled in

It writes `design.md` in the spec's folder and changes nothing else. It starts
no subagents of its own.

Wait for the reviewer. Do not cancel it, and do not design or compare
yourself when a subagent is available.

If no subagent is available, write the design yourself from the spec alone
before you look at the target's code again, then compare. Say in the verdict
that the review is not blind. Say the same when the reviewer's list shows it
had read the target, or a text that describes how the target is built.

### Reviewer brief

**Phase 1 (design).** From the spec and the code around the target alone, design
the target. Cover the modules or functions and their responsibilities, the data
flow, the names, and a rough size in lines. Write this to `<design path>`. Until
that file is written, do not read the target's files, installed copies of them,
notes or reviews that quote them, the branch diff, or `git log`. For a branch,
read surrounding code at `<base>` with `git show <base>:<path>` (or
`git ls-tree` or `git grep ... <base>`), not from the working tree. For existing
code, read only the listed callers and callees in the working tree. At the top
of `design.md`, list everything you had read by then, including instructions
your tool loaded by itself.

**Phase 2 (compare).** Read the target's code and `git log -p` over the branch
commits (plus `git diff` if there are uncommitted changes), or over the target's
paths for existing code. Do not change `design.md`. Your report should cover:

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
