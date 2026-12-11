# Codex reviewer

Defaults: model `{{defaults.codex_model}}`, effort `{{defaults.codex_effort}}`.

## Target

For a branch against a base, use the standard diff review with `--base <base>`.
Codex always runs through the CLI below, in T3 Code too: its `/review` does not
work through a delegate.

## Run

Set `REVIEW_REPO`, `REVIEW_MODEL`, `REVIEW_EFFORT`, and `REVIEW_DIR` to the
absolute repository path, selected model, selected effort, and artifact
directory. Start the shell command of every run with these lines:

```bash
cd "$REVIEW_REPO" &&
REVIEW_GIT_DIR=$(git rev-parse --path-format=absolute --git-common-dir) &&
REVIEW_FILES=$(jq -nr --arg repo "$REVIEW_REPO" --arg git "$REVIEW_GIT_DIR" \
  '"{\":root\"=\"read\",\":tmpdir\"=\"write\",\"/tmp\"=\"write\",\($repo | @json)=\"read\",\($git | @json)=\"read\"}"') &&
```

For a standard diff review, choose exactly one target: `--uncommitted`,
`--base <branch>`, or `--commit <sha>`, and continue with:

```bash
codex -C "$REVIEW_REPO" -c "permissions.review.filesystem=$REVIEW_FILES" \
  -c 'default_permissions="review"' -a never \
  exec -m "$REVIEW_MODEL" -c "review_model=\"$REVIEW_MODEL\"" \
  -c "model_reasoning_effort=\"$REVIEW_EFFORT\"" \
  -o "$REVIEW_DIR/report.md" review --uncommitted \
  </dev/null >"$REVIEW_DIR/run.log" 2>&1
```

Replace `--uncommitted` with the selected target flag. Do not combine target
flags with a custom prompt.

For a custom prompt (a plan, selected files, or a specific question), write
`$REVIEW_DIR/prompt.md` and continue with:

```bash
codex -C "$REVIEW_REPO" -c "permissions.review.filesystem=$REVIEW_FILES" \
  -c 'default_permissions="review"' -a never \
  exec -m "$REVIEW_MODEL" -c "model_reasoning_effort=\"$REVIEW_EFFORT\"" \
  -o "$REVIEW_DIR/report.md" - \
  <"$REVIEW_DIR/prompt.md" >"$REVIEW_DIR/run.log" 2>&1
```

The reviewer's commands may read every file and write only under `/tmp` and
`$TMPDIR`, without network: `mktemp`, `go build`, and Maven need a temp folder
even to check something. The repository and its git directory are named
read-only because either may itself sit under a temp folder. A worktree's git
directory sits in the main checkout, so it is named separately. Never add
`-s`: Codex then ignores these permissions, and `-s read-only` makes the temp
folders read-only too. The `sandbox:` line near the top of `run.log` must read
`custom permissions`. If it reads anything else, a `sandbox_mode` in the
user's Codex config has replaced the permissions: stop the reviewer and tell
the user.

## Read result

Read `$REVIEW_DIR/report.md`.
