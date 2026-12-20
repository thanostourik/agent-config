---
name: with-verification
metadata:
  harness: "claude-code, codex, grok, cursor, gemini"
description: Use when the user adds "with verify" or "with verification" to a task as an instruction to verify it with the project's verify skill. Not when verification is only the topic.
---

# with-verification

The user wants this task verified with the project's `verify-<app>` skill
before you call it done. That skill lives either in this repository or in a
**companion repo**: a separate git repo next to the app checkouts that holds
only the agent files, with an `apps` file that lists the app repos.

Find the skill before you change anything, so a missing one shows up early.
Drive nothing until the task has changed code.

## 1. Find the verify skill

Run this skill's bundled `companion` executable from the app checkout.
Use its absolute path for every call.

```sh
companion find
```

- `local <skill>` means the project has its own skill. Follow the applicable
  local skill and skip the rest of this file.
- `companion <app> <skill>` names the app and its skill folder in a sibling
  repository. The lookup works from a worktree too.

Only when there is no local skill and the companion lookup returns zero
or multiple matches, ask which companion and app to use with the question
tool. Honor an explicit choice.

## 2. Verify from the companion

Once the code is ready, lock the companion before working in it. Keep the
printed path as `<session>` across commands.

```sh
companion lock <app> "<skill>"
```

If the lock fails, stop and report the error. Only the user may remove
another run's lock after confirming that run is gone.

Read `<skill>/SKILL.md` and follow it for this checkout's diff against its
base. Its paths are relative to `<skill>`.
Ask before changing recipes as described below.

Run every `bin/verify` command through the helper from the app checkout.
It sets `APP_<NAME>` to this checkout. For example, run

```sh
companion verify "<session>" affected
```

Keep the lock through cleanup and any branch switch. Release it last,
even after a failure.

```sh
companion unlock "<session>"
```

### Recipe changes

The skill updates recipes as part of the change when the change adds, alters, or removes
behavior. In a companion, those recipes are in another repo. Ask the user with your question
tool:

- **Report only:** leave the recipes as they are. Drive the affected features as they
  stand, and list the behavior no recipe checks yet as not verified.
- **Update now:** with a clean companion, create a branch there, update the recipes as the
  skill says, and drive. Then commit, push, open a PR in the companion, and switch the
  companion back to the branch it was on. A companion with uncommitted changes stops this
  choice: tell the user.

Report as the skill's Report section says, and add the companion PR link when there is one.
