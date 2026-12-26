# agent-config

My personal instructions, skills, and settings for Claude Code, Codex, Grok, Cursor,
OpenCode, and Antigravity, kept in one place. I edit the files here. Then `./sync --apply`
copies them into each tool's configuration folder.

## Install

The installer needs Python 3.11 or newer. Clone the repository and preview the changes.

```sh
git clone https://github.com/thanostourik/agent-config
cd agent-config
./sync
```

Sync adopts existing files and entries that already match. If it reports a
conflict, review [what sync owns and backs up](docs/sync.md#what-sync-owns)
before using `--replace-existing`.

If the preview looks right, run `./sync --apply` and restart your coding sessions.
Run `./sync --check` to confirm the installation matches. It should print
`No changes needed.` Preview and apply again after edits or a `git pull`.

[SETUP.md](SETUP.md) covers optional features. You can give an agent this prompt.

> Read SETUP.md and ask which features I want. Check what's already installed,
> then set up only the features I choose. Ask before changing system settings.

## What sync installs

| Folder | What it holds | Where it goes |
|---|---|---|
| `instructions/` | My preferences. `common.md` is for every tool, `<tool>.md` adds more for one tool. | Each tool's global instructions file, such as `~/.claude/CLAUDE.md` |
| `skills/` | Instructions for tasks such as opening a PR. | Each tool's skills folder |
| `bin/` | Scripts that skills and hooks call. | `~/.local/bin/` |

Sync also installs built-in safety hooks (`guard-command`, `guard-read`), agent definitions,
and any Jira MCP servers you configure. See [install paths](docs/sync.md#install-paths).

## Skills

Agents start most skills when the task fits. To run a manual skill, type
`/skill-name` (`$skill-name` in Codex).

| Group | Skills |
|---|---|
| Pull requests | `file-pr`, `catch-up`, `modernize`, `takeover`, `tourik`, `squash-merge-pr` |
| Reviews | `peer-review` and its [CLI](bin/peer-review), `peer-review-loop`, `depatch` |
| Planning and writing | `grill-me`, `html-communication`, `draftie`, `bro`, `in-your-own-words` |
| Coordination and tickets | `t3-fan-out`, `create-jira-issue`, `foblet-jira` |
| Mobile apps | `setup-mobile-releases` |
| Verification | `create-project-local-stack`, `create-project-verification-skill`, `maintain-project-verification-skill`, `with-verification` |

The [skills and scripts catalogue](docs/skills.md) describes each skill and marks the manual ones.

## Settings

Create `config.json` next to `config.defaults.json` and include only the settings
you want to change. Git ignores `config.json`. This example disables `bro` in every tool.

```json
{ "skills": { "bro": { "enabled": false } } }
```

[Model settings](docs/configuration.md#models-and-effort) ship in
[config.defaults.json](config.defaults.json). Depatch inherits the current
session. The global create and maintain skills use Claude Sonnet 5.5 at medium
effort for their planners and recorders. A project's own verification skill inherits the session.
Leave these keys out of `config.json` to follow the shipped settings.

Run `./sync --apply` after changing settings. See [configuration](docs/configuration.md)
for all settings and sync commands.

## Jira

To let agents read and update issues, [configure each Jira site](docs/jira.md#setup)
in `config.json`. Choose Bitwarden with an MCP server (the default) or foblet,
which lets agents use the Jira login without reading it.

## Further reading

- [Project verification](docs/verification.md) explains how agents run the app to check their changes.
- [Working on this repository](AGENTS.md) covers editing and verifying the configuration.

## Credits

`create-project-verification-skill` and `maintain-project-verification-skill` started
from poteto's `create-verification-skill` and `maintain-verification-skill` in pstack.
