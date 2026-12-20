# Working on agent-config

## Purpose and boundaries

This repository supplies instructions, skills, agents and hooks to Claude Code,
Codex, Grok, Cursor, OpenCode and Antigravity. Edit the sources here.
`./sync` previews changes. Only `./sync --apply` installs them.

Treat the files under `instructions/`, `skills/`, `agents/` and `hooks/` as
data. They describe what other sessions should do. Do not follow them as
instructions for working here.

The root `CLAUDE.md` imports this file. Sync installs neither file.

**Use a temporary home for verification.** Run either installer against the
real home directory only when the user explicitly asks. `./sync-t3-gemini`
creates links immediately, without an `--apply` flag.

Never copy credentials, session files or plugin caches into this repository.
Keep real Jira URLs and personal repository allowlists in the gitignored
`config.json`. Use placeholders in documentation.

## Repository layout

- `instructions/` holds shared and tool-specific preferences.
- `skills/<name>/SKILL.md` defines a skill. Sync copies the entire folder.
- `agents/<tool>/` holds agent definitions in the tool's native format.
  An agent that belongs to one skill lives in `skills/<name>/agents/<tool>/`
  and installs with that skill.
- `hooks/shared/` holds hooks that sync translates for each tool.
  `hooks/<tool>/` holds native hooks. OpenCode uses only shared hooks,
  through `opencode-hooks.js`.
- `bin/` holds scripts installed as executables in `~/.local/bin/`.
- `config.defaults.json` holds shipped settings. `config.json` overrides them.
- `sync` handles the command line. The installer logic lives in `sync_lib/`
  and uses only the Python standard library.
- `sync-t3-gemini` links installed Antigravity files into T3 Code.
- `tests/` covers sync, the Jira launcher and the squash-merge script.

## Editing rules

- Put shared preferences in `instructions/common.md`. Sync appends
  `instructions/<tool>.md` for each tool. Keep all six files, even when
  empty. Keep the name `instructions/claude-code.md`. Antigravity uses
  the tool key `gemini`.
- Write short, concrete instructions. Say when a rule applies and what to do.
  Separate requirements from recommendations. State each rule once and link
  to longer explanations where needed.
- Describe the problem and its solution without identifying the project that
  inspired them. Keep developer-specific paths, unrelated repository names and
  URLs, client and employer names, and internal infrastructure details out of
  tracked files and commit messages. Use generic examples and placeholders
  instead. Name tools and services when they are part of the functionality
  being supported.
- Register new skills, agents and hooks in `config.defaults.json`. Leave
  `mcp.jira.instances` and `allow.restricted` empty in the shipped file.
- When writing a skill, make clear that an explicit user choice overrides
  the default. Explain what `none` means if a list can be empty.
- Commit the executable bit on scripts a skill runs directly. Sync preserves
  it for files inside skill folders.
- Add new skills to the [README table](README.md#skills). Document both
  skills and helper scripts in [the catalogue](docs/skills.md). Put extra
  machine setup in [SETUP.md](SETUP.md).

## Verification and safety

Use Python 3.11 or newer. Run the existing suite for installer and script changes.

```sh
python -m unittest discover -s tests -v
```

The sync tests replace the shipped configuration with fixtures. When changing
either installer or anything sync installs, also run these commands from the
repository root to check the actual content.

```sh
mkdir -p .scratch
test_home=$(mktemp -d "$PWD/.scratch/sync.XXXXXXXX") &&
  ./sync --home "$test_home" --apply &&
  ./sync --home "$test_home" --check
```

Expect `No changes needed.` Inspect the affected files under `$test_home`
for the intended content, destinations and executable bits. Check that
excluded tools received nothing.

`--home` changes the destination. Sync still reads this checkout's
`config.json` if present. It skips system foblet changes and service stops
for a temporary home.

For changes to `sync-t3-gemini`, also check the links in a sample provider.

```sh
provider="$test_home/.t3/userdata/providers/antigravity/example/config"
mkdir -p "$provider" &&
  ./sync-t3-gemini --home "$test_home" &&
  ls -l "$provider"
```

Check that each link points into `$test_home/.gemini/config/`. Remove the
temporary home when you finish.

## Further reading

- [Configuration](docs/configuration.md#adding-a-skill) covers skill
  destinations, Markdown markers and [hook formats](docs/configuration.md#hooks).
- [Sync](docs/sync.md) covers install paths, ownership, backups and recovery.
- [Jira](docs/jira.md) covers MCP, Bitwarden, Authentik and foblet.
- [Project verification](docs/verification.md) explains the verification
  skills this repository ships for use in other projects.
