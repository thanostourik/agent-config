# Claude

## Defaults

Model `{{defaults.providers.claude.model}}`, effort `{{defaults.providers.claude.effort}}`.

## How to run

Use Claude Code's local CLI in every host. Keep the sandbox and permission
flags. Never add `--fix`, `--comment`, `--post` or `ultra`.

## Target

Set `REVIEW_TARGET` to an empty string for all uncommitted changes or the
current branch in a clean tree. Otherwise supply a branch name, commit SHA
or paths. Use a custom prompt for a non-default base, a narrower diff or a
specific question.

## Command

Protect both the worktree and its shared Git directory.

```bash
cd "$REVIEW_REPO" &&
REVIEW_GIT_DIR=$(git rev-parse --path-format=absolute --git-common-dir) &&
REVIEW_SANDBOX=$(jq -nc --arg repo "$REVIEW_REPO" --arg git "$REVIEW_GIT_DIR" \
  '{sandbox: {enabled: true, failIfUnavailable: true,
    autoAllowBashIfSandboxed: true, allowUnsandboxedCommands: false,
    filesystem: {denyWrite: [$repo, $git]}}}') &&
claude -p --model "$REVIEW_MODEL" --effort "$REVIEW_EFFORT" \
  --allowedTools "Read,Glob,Grep" --settings "$REVIEW_SANDBOX" \
  --permission-mode dontAsk --strict-mcp-config --no-session-persistence \
  --output-format json "/code-review $REVIEW_EFFORT $REVIEW_TARGET" \
  </dev/null >"$REVIEW_DIR/result.json" 2>"$REVIEW_DIR/run.log"
```

For a custom prompt, replace the quoted slash command with
`"$(cat "$REVIEW_DIR/prompt.md")"`.

## Result

Read `jq -r .result "$REVIEW_DIR/result.json"` and
`jq .permission_denials "$REVIEW_DIR/result.json"`. Report failure if any
action was denied or the report fails to show that Claude read the target.
