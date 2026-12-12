# Gemini through Antigravity

## Defaults

Model `{{defaults.providers.gemini.model}}`, effort `{{defaults.providers.gemini.effort}}`.

## How to run

Use Antigravity in T3 Code. Outside T3 use a fresh native subagent only
inside Antigravity with matching model and effort. Otherwise report Gemini
unavailable. There is no standalone headless CLI.

## Target

Use a custom prompt. Include `git diff HEAD` plus untracked files for
uncommitted changes, `git diff <base>...<branch>` for branches, or
`git show <sha>` for a commit. For other tasks specify paths and the question.

## Command

In T3 confirm the selected model and `thought_level` in
`orchestrator_capabilities`. Call `delegate_task` with the prompt text,
`mode: "async"`, `role: "review"` and
`target: {providerInstanceId: "antigravity", model: <model>, options: {thought_level: <effort>}}`.
The delegate has no read-only sandbox. Check HEAD and status when it finishes.

Give a native subagent the same prompt.

## Result

Read the delegate or subagent summary. Fail if it does not show that
Gemini inspected the target.
