# agent-config

My personal instructions, skills, and settings for Claude Code, Codex, Grok, Cursor,
OpenCode, and Antigravity, kept in one place. I edit the files here. Then `./sync --apply`
copies them into each tool's configuration folder.

## Install

You need Python 3.11 or newer. There is nothing else to install.

```
git clone https://github.com/thanostourik/agent-config
cd agent-config
./sync            # show what would change, write nothing
./sync --apply    # write the changes
```

Run `./sync --apply` again after every edit or `git pull`.

Sync adopts existing files and entries that already match. If it finds a conflict,
it stops and names the item. Review the [ownership and backup rules](docs/sync.md#what-sync-owns)
before using `./sync --apply --replace-existing`.

Some features need extra machine setup beyond copied files, such as Jira, peer reviews,
Android verification, stacked PRs, Codex hooks, and T3 Code Antigravity. Their steps are in
[SETUP.md](SETUP.md). You can let an agent handle them by pasting this into a new session:

```
Follow SETUP.md in this repository and complete every setup the tools in this repo need.
```

## What sync installs

| Folder | What it holds | Where it goes |
|---|---|---|
| `instructions/` | My preferences. `common.md` is for every tool, `<tool>.md` adds more for one tool. | Each tool's global instructions file, such as `~/.claude/CLAUDE.md` |
| `skills/` | Skills: instructions for one kind of task, such as opening a PR. | Each tool's skills folder |
| `bin/` | Scripts that skills and hooks call. | `~/.local/bin/` |

Sync also installs built-in safety hooks (`guard-command`, `guard-read`), agent definitions,
and Jira MCP servers. See [install paths](docs/sync.md#install-paths) for each tool.

## Skills

The agent starts most skills by itself when the task fits. Some are manual: they run
only when you type `/skill-name` (`$skill-name` in Codex).

| Group | Skills |
|---|---|
| Pull requests | `file-pr`, `modernize`, `takeover`, `tourik`, `squash-merge-pr` |
| Reviews | `peer-review` and its [CLI](bin/peer-review), `peer-review-loop`, `depatch` |
| Planning and writing | `grill-me`, `html-communication`, `draftie`, `bro` |
| Coordination and tickets | `t3-fan-out`, `create-jira-issue`, `foblet-jira` |
| Verification | `create-project-local-stack`, `create-project-verification-skill`, `maintain-project-verification-skill`, `with-verification` |

[docs/skills.md](docs/skills.md) says what each one does.

## Settings

The shipped settings are in `config.defaults.json`. To change one, create `config.json`
next to it and put only that setting there. Git ignores `config.json`. For example, this
removes the `bro` skill from every tool:

```json
{ "skills": { "bro": { "enabled": false } } }
```

Then run `./sync --apply`. [docs/configuration.md](docs/configuration.md) lists
everything you can set.

## Jira

Sync can give every tool access to your Jira sites, so an agent can read and write issues.
You add each Jira URL to `config.json`. [SETUP.md](SETUP.md#jira-mcp) has the steps.

Agents need your Jira login. You choose for each Jira site where it comes from:

| | Bitwarden (the default) | foblet |
|---|---|---|
| Setting on the instance | none | `"foblet": true` |
| What the agent uses | a Jira MCP server | the `foblet jira` command, through the `foblet-jira` skill |
| Who holds the login | your own user (Bitwarden, cached in memory by `jira-cred-agent`) | foblet, a background service that runs as its own Linux user |
| Can an agent read the login? | yes | no |
| What the machine needs | the Bitwarden CLI (`bw`), and your master password once | [foblet](https://github.com/thanostourik/foblet), installed and connected to your password manager |

A site without `"foblet": true` keeps using Bitwarden and never needs foblet. To switch a
site, add `"foblet": true` to it and run `./sync --apply`. Sync handles the rest, including
Authentik sign-in if the site sits behind one; [SETUP.md](SETUP.md#with-foblet) has the
details and how to switch back.

## More

- [docs/skills.md](docs/skills.md): every skill, its modes, and every helper script.
- [docs/configuration.md](docs/configuration.md): all settings and `./sync` commands.
- [docs/verification.md](docs/verification.md): how an agent runs the real app to prove
  its change works.
- [SETUP.md](SETUP.md): extra machine setup for Jira, peer reviews, Android verification,
  stacked PRs, Codex hooks, and T3 Code Antigravity.
- [docs/sync.md](docs/sync.md) explains what sync installs, replaces and backs up.
- [docs/jira.md](docs/jira.md) explains Jira access through Bitwarden and foblet.
- [AGENTS.md](AGENTS.md) covers editing and verifying changes to this repository.

## Credits

`create-project-verification-skill` and `maintain-project-verification-skill` started
from poteto's `create-verification-skill` and `maintain-verification-skill` in pstack.
