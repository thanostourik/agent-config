# Cursor Grok

## Defaults

Model `{{defaults.providers.cursor-grok.model}}`, effort `{{defaults.providers.cursor-grok.effort}}`.

## How to run

Use `cursor-agent` locally in every host. Check `cursor-agent --list-models`
if the combined `<model>-<effort>` ID is unavailable.

## Target

Cursor has no native review. Use a custom prompt. For branches include
`git diff <base>...<branch>`.

## Command

Create `$REVIEW_DIR/cursor-config/cli-config.json` with these permissions
so Cursor cannot inherit broader approvals.

```json
{
  "version": 1,
  "editor": { "vimMode": false },
  "approvalMode": "allowlist",
  "permissions": {
    "allow": ["Read(**)"],
    "deny": ["Write(**)"]
  }
}
```

Run in a fresh empty workspace outside the repository. Keep the sandbox
enabled and use JSON to capture all messages.

```bash
REVIEW_WORKSPACE=$(mktemp -d) &&
CURSOR_CONFIG_DIR="$REVIEW_DIR/cursor-config" cursor-agent -p --trust \
  --sandbox enabled --workspace "$REVIEW_WORKSPACE" \
  --model "$REVIEW_MODEL-$REVIEW_EFFORT" \
  --output-format json "$(cat "$REVIEW_DIR/prompt.md")" \
  </dev/null >"$REVIEW_DIR/result.json" 2>"$REVIEW_DIR/run.log"
```

## Result

Read `jq -r .result "$REVIEW_DIR/result.json"`. Fail if the report does
not show that Cursor read the target. Remove the empty workspace after use.
