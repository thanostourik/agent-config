# Codex

## Defaults

Model `{{defaults.providers.codex.model}}`, effort `{{defaults.providers.codex.effort}}`.

## How to run

Use the CLI even in T3 Code. A delegate cannot run Codex's native review.

## Target

Choose one flag for a native review: `--uncommitted`, `--base <base>` for
the current branch, or `--commit <sha>`. Use a custom prompt for other
targets or specific questions.

## Command

Start both commands with this permission setup. It keeps the repository
and shared Git directory read-only even under a writable temp directory.

```bash
cd "$REVIEW_REPO" &&
REVIEW_GIT_DIR=$(git rev-parse --path-format=absolute --git-common-dir) &&
REVIEW_FILES=$(jq -nr --arg repo "$REVIEW_REPO" --arg git "$REVIEW_GIT_DIR" \
  '"{\":root\"=\"read\",\":tmpdir\"=\"write\",\"/tmp\"=\"write\",\($repo | @json)=\"read\",\($git | @json)=\"read\"}"') &&
```

For native review, replace `--uncommitted` with the selected flag.

```bash
codex -C "$REVIEW_REPO" -c "permissions.review.filesystem=$REVIEW_FILES" \
  -c 'default_permissions="review"' -a never \
  exec -m "$REVIEW_MODEL" -c "review_model=\"$REVIEW_MODEL\"" \
  -c "model_reasoning_effort=\"$REVIEW_EFFORT\"" \
  -o "$REVIEW_DIR/report.md" review --uncommitted \
  </dev/null >"$REVIEW_DIR/run.log" 2>&1
```

For a custom prompt, omit all target flags.

```bash
codex -C "$REVIEW_REPO" -c "permissions.review.filesystem=$REVIEW_FILES" \
  -c 'default_permissions="review"' -a never \
  exec -m "$REVIEW_MODEL" -c "model_reasoning_effort=\"$REVIEW_EFFORT\"" \
  -o "$REVIEW_DIR/report.md" - \
  <"$REVIEW_DIR/prompt.md" >"$REVIEW_DIR/run.log" 2>&1
```

Never add `-s`. Check `run.log` at startup. Stop and report a permissions
override unless the `sandbox:` line says `custom permissions`.

## Result

Read `$REVIEW_DIR/report.md`.
