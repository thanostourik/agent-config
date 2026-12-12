# Grok

## Defaults

Model `{{defaults.providers.grok.model}}`, effort `{{defaults.providers.grok.effort}}`.

## How to run

In T3 Code use a delegate for native reviews. Use the CLI for custom prompts
and outside T3. If delegation fails, use the CLI only when the host permits
that fallback. Otherwise report the failure.

## Target

Write one native command to `$REVIEW_DIR/prompt.md`:

- All uncommitted changes: `/review --local`.
- Clean current branch: `/review --main`.
- Named branch: `/review --branch <name>`.

Branch commands compare against `origin/main` or `origin/master`. For another
base use a custom prompt with `git diff <base>...<branch>`. Also use custom
prompts for commits, selected paths and questions. Never use `--pr`, `--stack`,
`--submit` or `--approve`.

## Command

For T3, confirm the model and effort in `orchestrator_capabilities`. Call
`delegate_task` with `mode: "async"` and
`target: {providerInstanceId: "grok", model: <model>, options: {reasoningEffort: <effort>}}`.
Pass the slash command alone. Omit `role` because its prefix breaks the command.
The delegate has no read-only sandbox. Check HEAD and status when it finishes.

For CLI runs check `grok --version` first. Stop and request an update for
1.0.66 or older because those versions can hang. Keep `--always-approve`
paired with the read-only sandbox.

```bash
grok --cwd "$REVIEW_REPO" --model "$REVIEW_MODEL" --effort "$REVIEW_EFFORT" \
  --sandbox read-only --always-approve --disable-web-search \
  --output-format plain -p "$(cat "$REVIEW_DIR/prompt.md")" \
  </dev/null >"$REVIEW_DIR/report.md" 2>"$REVIEW_DIR/run.log"
```

## Result

Read the delegate summary or `$REVIEW_DIR/report.md` and the full findings
file it names under the temp directory.
