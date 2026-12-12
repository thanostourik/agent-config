# Agent configuration repository

This repository holds my personal instructions, skills, and agent definitions
for six AI coding tools: Claude Code, Codex, Grok, Cursor, OpenCode, and
Antigravity.
I edit the files here. Then I run `./sync`, which copies them into each tool's
configuration folder in my home directory.

## What this file is

This `AGENTS.md` explains how to work on this repository. The root `CLAUDE.md`
only imports it, so Claude Code sees the same text. Sync does not install
either file.

The files under `instructions/`, `skills/`, `agents/`, and `hooks/` are content that
other sessions will use later. While you edit this repository, treat them as
data. Do not follow them as rules.

Two things to keep as they are:

- The empty `instructions/<tool>.md` files. Sync fails if one is missing.
- The name `instructions/claude-code.md`. Do not rename it to `CLAUDE.md`.

## Layout

- `instructions/common.md`: preferences that apply to all six tools.
- `instructions/<tool>.md`: extra preferences for one tool. Sync joins the
  common file and the tool file into one installed file. The common part comes
  first.
- `skills/<name>/`: a skill installed to every tool unless its `harness`
  field selects destinations. See "Skill destinations" below.
- `agents/<tool>/<name>.*`: an agent definition for one tool.
- `hooks/<tool>/<name>.json`: one hook for one tool, in that tool's native
  shape: an object of event name to list of hook items, the same object that
  sits under the tool's `hooks` key. Only Claude Code, Codex, Grok, Cursor,
  and Antigravity accept these. OpenCode runs hooks only from plugin code, so
  it takes only shared hooks.
- `hooks/shared/<name>.json`: one hook for every tool with hooks, written once
  in a neutral shape that sync translates. See "Hooks" below.
- `bin/<name>`: a script that hooks or skills call. Sync installs it into
  `~/.local/bin/`, executable. `modernize` and `squash-merge-pr` need `git`, a logged-in `gh`, and `jq`,
  and `squash-merge-pr` calls `modernize` from its own folder.
  `peer-review` prepares one review, runs a local CLI or prints a task for
  the caller to delegate, and checks Git state. It needs Python and Git.
  `usage-report` reads the Codex and Claude Code session logs and prints what
  each session and its subagents cost in tokens. It needs only Python.
  `verify-time` reads the Claude Code session logs and prints where the time
  of fix and build runs went inside a project's `bin/verify`. It needs only
  Python.
  `guard-command` is a pre-command hook script that blocks irreversible
  system-wide destructive commands (Docker prunes, bulk Docker removals,
  recursive `rm` on root/home/system directories, and raw disk writes), env
  dumps, and shell reads of `.env`, private key, and credential files across
  Claude Code, Codex, Grok, Cursor, OpenCode, and Antigravity. It needs only Python.
  `guard-read` is a pre-read hook script that blocks file read and search tools
  from opening `.env`, private key, and credential files across those same six
  tools. It needs only Python.
  `mcp-atlassian-start` bridges a coding tool's stdio MCP connection to a
  persistent, sandboxed `mcp-atlassian` HTTP daemon (`systemd` user unit
  `jira-mcp-<hash>`) running pinned `uvx mcp-atlassian==<version>` inside `bwrap`
  (bubblewrap) with no access to runtime sockets or the user's home directory
  except a read-only bind of `~/.mcp-atlassian/files` (`MCP_ATLASSIAN_FILES_DIR`)
  for staging Jira attachments.
  The daemon listens on `127.0.0.1` at a random secret path stored in a `0600`
  state file in `XDG_RUNTIME_DIR`, so thread starts connect in milliseconds
  instead of booting Python and FastMCP on every thread. systemd runs the
  daemon outside any sandbox a thread is in. A sandboxed session has its own
  `127.0.0.1`: there the script reaches the daemon at the address that the
  session's `/etc/hosts` gives for `host.docker.internal`. Pass `--gate <name>`
  when Authentik sits in front of that Jira and deletes the Authorization header.
  The flag starts `jira-gate-proxy`, which sends the Authentik username and app
  password in that header, logs in to Jira lazily on the first request with the
  real Bitwarden login, and keeps the session cookie. `mcp-atlassian` talks
  only to the proxy using a random per-session token, so `mcp-atlassian` never
  sees the real Jira or Authentik passwords, and `mcp-atlassian-start` rewrites
  proxy localhost links back into Jira links. Jira builds attachment addresses
  from its own address, and `mcp-atlassian` downloads only from the address it
  was given, so the proxy points those addresses in Jira's replies at itself.
  The Authentik username and app
  password are a second Bitwarden login, found by its name `<name>` (upper and
  lower case do not matter), not by a URI: the same gate sits in front of every
  service, so the item has none.
  Two items with that name stop the script. Sync adds `--gate <name>` when the
  instance sets `"gate": "<name>"`.
  `jira-cred-agent` (systemd user unit `jira-cred-agent`, `0600` Unix socket in
  `XDG_RUNTIME_DIR`) caches only the fetched Jira and gate logins in RAM.
  Bitwarden is unlocked once per desktop session via a short-lived `bw unlock`
  call, only those logins are read, and Bitwarden is never left unlocked or
  running. `systemctl --user stop jira-cred-agent` clears the cached
  credentials from RAM and removes the socket; stopping `jira-mcp-<hash>` stops
  the persistent MCP daemon. When a Jira instance that uses Bitwarden is configured, sync also
  writes `~/.config/agent-config/jira-urls`, one Jira URL per line, followed
  by a tab and the gate login's name when there is one, and the login
  autostart entry
  `~/.config/autostart/jira-vault-unlock.desktop`, which runs
  `mcp-atlassian-start --unlock` to pre-cache the logins and warm up the
  persistent daemon(s) at login, not in a thread's first turn. Desktops without
  XDG autostart (a bare window manager) need that command in their own startup
  config.
- `opencode-hooks.js`: the OpenCode plugin that runs shared hooks. Sync
  fills in the enabled hooks and installs it. See "Hooks" below.
- `config.defaults.json`: the shipped settings for skills, agents, hooks, and
  Jira MCP. The optional, gitignored `config.json` overrides single settings:
  sync merges objects key by key, and any other value replaces the shipped
  one. Set `enabled` to `false` on what you do not want. A missing entry means
  on. Instructions and `bin/` always install. `skills.<name>.defaults` fills
  that skill's Markdown markers; see "Configurable skill defaults" below.
  `allow.restricted` lists the repos that allow restricted actions; see
  "Restricted actions" below.
  Disabling an item removes the copies sync installed for it, the same way
  deleting its source does.
  Each entry is keyed by the item's name: a skill by its folder name, an agent
  by its file name without the extension, a hook by its file name without
  `.json`. One entry switches that item for every tool. For example,
  `"skills": {"bro": {"enabled": false}}` removes `bro` from all tools.
  `mcp.jira.instances` holds Jira URLs. It is empty in `config.defaults.json`;
  add instances only in `config.json`. `"gate": "<name>"` on an instance names
  the login item of the Authentik gate, in Bitwarden and in Passbolt, and adds
  `--gate <name>`. The name is one line, without `://`, or foblet would take it
  for an address. A missing `gate` and `"gate": false` keep the direct
  connection.
  `"foblet": true` on an instance replaces its MCP server with the
  `foblet-jira` skill: foblet, a separate service that runs as its own Linux
  user, holds the login, and agents call `foblet jira --url <url>`. Its URL
  must be `https://host` or `https://host/path`, with a host name, no login,
  query, fragment, space, apostrophe, control or non-ASCII character, no `.` or
  `..` segment, valid `%` escapes, and a port, if any, without leading zeros. A skill whose `SKILL.md` holds
  `{{jira.foblet}}` gets the URLs of those instances there, joined like a
  skill default list, and installs only when at least one instance uses
  foblet. With a `gate` too, sync installs the foblet module
  `<key in lower case>-gate`: a `basic` front login for the URL's host with
  the entry that `gate` names. It runs `sudo foblet module add` on a copy in a
  folder only root can write (`sudo -A` when `SUDO_ASKPASS` is set), and
  `sudo foblet module rm` once the module is no longer wanted. It removes
  every module that goes or changes before it adds any, because foblet refuses
  a module whose host another module holds, and removes a module again when
  its add fails. Its first line marks it as sync's: sync removes only modules
  with that mark, and stops on an unmarked module with the name it wants. When
  a foblet instance's URL is still in `jira-urls`, sync then stops
  `jira-cred-agent` and `jira-mcp-*`, so Bitwarden's copy of that login leaves
  memory. Both happen before sync writes any file, so a refused `sudo` changes
  nothing. With a
  foblet instance, sync first checks that `foblet module list` shows the
  official `jira` module. It does all this only when it runs for the real
  home folder, never with `--home` set to another folder. foblet sends a
  front login with every request to its host, so a gated foblet instance that
  shares its host with another foblet instance stops sync, and so does a gated
  foblet instance on Jira Cloud, whose API token needs the same header. A foblet instance
  needs no Bitwarden, so it adds nothing to `jira-urls` or the autostart
  entry. A missing `foblet` and `"foblet": false` keep Bitwarden.
  One Bitwarden instance is installed as MCP
  server `jira`; two or more use the instance keys. An instance key starts
  with a letter and uses only letters, digits, `_`, and `-`. Sync merges those
  servers into each tool's MCP config and never writes credentials.
- `SETUP.md`: extra machine-setup steps for anything sync installs. Sync does
  not copy this file. Add a section when a tool needs something besides
  `./sync`.
- `README.md` and `docs/`: the guide for people. The README stays short and
  links to `docs/skills.md`, `docs/configuration.md`, and
  `docs/verification.md` for the details. Sync does not copy them. When you
  add a skill or script, add it to the README's table and to `docs/skills.md`.
- `sync`: the install script. Plain Python with no extra packages. Its code
  lives in `sync_lib/`, one module per area: `common` (paths and shared
  helpers), `config`, `skills`, `hooks`, `jira` (Jira and foblet), `mcp` (MCP
  servers and TOML editing), `entries` (sync's entries inside tool-owned
  files), `state` (ownership and file writes), and `desired` (what to
  install). `sync` itself holds only the command line and the run.
- `tests/test_sync.py`: tests for the install script.

If a skill or agent folder does not exist or is empty, sync skips it. Create
`skills/<name>/` or `agents/<tool>/` only when you have a file to put in it.
When you add a skill, agent, or hook, add it to `config.defaults.json`
so the menu stays complete. Never put a Jira URL in that file.

## Skill destinations

Keep each skill in `skills/<name>/`. Without `metadata.harness`, it installs
into all six tools' skill folders. To select destinations, use this exact
format in the opening `SKILL.md` frontmatter:

```yaml
metadata:
  harness: "grok, opencode"
```

Allowed names: `claude-code`, `codex`, `grok`, `opencode`, `cursor`, `gemini`,
`agents`.
The list replaces the default. `agents` means `~/.agents/skills/`, which some
tools also read; it is included only when listed explicitly. Use two spaces,
double quotes, and one comma-separated line. Invalid or repeated names and
unsupported syntax stop sync before any write.

## Configurable skill defaults

To make a value in skill Markdown configurable, write `{{defaults.<name>}}`
and declare its shipped value in `config.defaults.json` under
`skills.<skill>.defaults.<name>`. Use dots to follow nested objects. For example,
`{{defaults.providers.codex.model}}` reads `model` under `providers.codex`.
Sync replaces the marker with the merged value. A value is a single-line string or a list of them. A list renders as
its items joined with `, `: `["codex-review", "grok-review"]` becomes
`codex-review, grok-review`. An empty list renders as `none`, so the skill
must say what `none` means. A list in `config.json` replaces the whole
shipped list. A marker without a value, or a value without a marker, stops
sync, even for a disabled skill. Keep the skill's wording that an explicit
user choice wins.

## Restricted actions

Some clients must not see agent work. Restricted actions are the ones that
show it: PR attribution and marking a PR ready for review. `allow.restricted`
lists where they are allowed. An entry is a GitHub owner, which allows all of
its repos, or one `owner/repo`:

```json
{ "allow": { "restricted": ["some-owner", "some-org/some-repo"] } }
```

`config.defaults.json` ships an empty list. Add repos only in `config.json`.
Sync replaces `{{allow.restricted}}` in instructions and skill Markdown with
the list, rendered like a skill default list. Another key under `allow`, an
entry of another shape, or a malformed `{{allow` marker stops sync.

## Where sync installs each file

| Tool | Instructions | Skills | Agents | Hooks | MCP |
| --- | --- | --- | --- | --- | --- |
| `claude-code` | `~/.claude/CLAUDE.md` | `~/.claude/skills/` | `~/.claude/agents/` | `~/.claude/settings.json` | `~/.claude.json` (`mcpServers`) |
| `codex` | `~/.codex/AGENTS.md` | `~/.codex/skills/` | `~/.codex/agents/` | `~/.codex/hooks.json` | `~/.codex/config.toml` (`mcp_servers`) |
| `grok` | `~/.grok/AGENTS.md` | `~/.grok/skills/` | `~/.grok/agents/` | `~/.grok/hooks/agent-config.json` | `~/.grok/config.toml` (`mcp_servers`) |
| `opencode` | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/skill/` | `~/.config/opencode/agent/` | `~/.config/opencode/plugin/agent-config-hooks.js` | `~/.config/opencode/opencode.json` (`mcp`) |
| `cursor` | `~/.cursor/rules/agent-config.mdc` | `~/.cursor/skills/` | `~/.cursor/agents/` | `~/.cursor/hooks.json` | `~/.cursor/mcp.json` (`mcpServers`) |
| `gemini` | `~/.gemini/config/AGENTS.md` | `~/.gemini/config/skills/` | `~/.gemini/config/agents/` | `~/.gemini/config/hooks.json` | `~/.gemini/config/mcp_config.json` (`mcpServers`) |
| `agents` (only through `harness`) | none | `~/.agents/skills/` | none | none | none |

`bin/` is not in the table. Every file in it goes to `~/.local/bin/`.

The `TOOLS` dictionary in `sync_lib/common.py` holds the instruction, skill, agent,
and hook paths. `SKILL_DESTINATIONS` adds `agents` to the skill paths. The MCP
destinations are `MCP_JSON` and `MCP_TOML` in `sync_lib/mcp.py`. To change a
path, change it there.

Sync merges Jira MCP into those MCP files without converting formats. Cursor,
Claude Code, and Antigravity get a `command` / `args` / `env` stdio server.
Codex and Grok get a TOML `[mcp_servers.<name>]` section with
`startup_timeout_sec = 180`. OpenCode gets `type: local` and a `command` array.
Every server's environment holds `DISPLAY`, `DBUS_SESSION_BUS_ADDRESS`, and `XDG_RUNTIME_DIR`, taken from the
shell that ran sync or from defaults, so `mcp-atlassian-start` can open its
Bitwarden password window. Other servers and keys in those files stay. It does
not touch MCP files when no Jira instance is configured and it has never
installed Jira.

The standard library cannot write TOML, so sync edits the Codex and Grok files
as lines and then parses the result. If anything besides its own tables
changed, it stops and writes nothing. A Jira server written as an inline table
or with dotted keys causes that: rewrite it as a `[mcp_servers.<name>]` table
or remove it by hand.

Each tool wants its own agent file format. Most read Markdown; Codex reads
TOML. Sync copies the file as it is and does not convert it.

## Hooks

A shared hook looks like this:

```json
{
  "harness": "claude-code, cursor",
  "event": "after-edit",
  "command": "$HOME/.local/bin/example --hook",
  "timeout": 30
}
```

Without `harness`, a shared hook installs to Claude Code, Codex, Grok, Cursor,
OpenCode, and Antigravity. When present, it selects only the listed tools from those six;
unknown or repeated names stop sync before any write. Per-tool hooks and agent
definitions use their tool directory and have no `harness` field. `event` must be a key
of the `HOOK_EVENTS` table in `sync_lib/hooks.py`, which maps it to each tool's event name
and item shape. Today that table
holds `after-edit`, `before-command`, and `before-read`. Add a row when a hook needs another event. `timeout`
is seconds. Keys other than these four stop sync. A name under `hooks` in
`config.json` that matches no hook file only prints a warning, so a removed
hook is still cleaned up. To keep one hook away from one tool, list the other
tools in its `harness`.

Sync merges the enabled hooks of each tool, sorted by name, into one object of
event name to hook items. Codex and Grok get it as `{"hooks": ...}` in their
hook files, Cursor as `{"version": 1, "hooks": ...}`. Antigravity's `hooks.json` holds
named hooks, so it gets `{"agent-config": ...}`. OpenCode has no hook file:
its hooks are functions in a plugin. Sync installs `opencode-hooks.js` with the
merged hooks filled in. Before a matching tool runs, the plugin sends the hook
command the same JSON that Claude Code sends (`tool_input` holds OpenCode's own
arguments, such as `filePath`), and blocks the tool when the command exits
with 2, using its stderr as the reason. Per-tool `hooks/opencode/` files stop
sync. Claude Code keeps hooks inside
`settings.json` next to other settings, so sync owns only the `hooks` key
there: it reads the installed `settings.json`, replaces that one key, and
writes the file back. If the file already has a `hooks` key that sync did not
write, the first install needs `--replace-existing`. A tool with no enabled
hook gets no file or key, and one installed earlier is removed.

`config.json` switches hooks by name, like skills. A shared hook and a per-tool
hook with the same name for the same tool stop sync before any write.

Cursor needs a short header at the top of its rules file, and sync adds it.
Cursor only reads home-folder rules for projects under `/path/to/projects`. For a
project somewhere else, it may not see them.

## Using sync

- `./sync` prints what it would change. It writes nothing.
- `./sync --check` exits with 0 when nothing needs to change, 1 when something
  does, and 2 when a destination is blocked or a file error happens.
- `./sync --apply` writes the changes. See "What sync owns" below for when it
  needs `--replace-existing`.
- `./sync --home /some/temporary/path` installs into that folder instead of
  the real home folder. Use this for testing. Sync still reads the source
  files from this repository.
- `./sync --clean-backups` deletes `~/.config/agent-config/backups/`. It
  changes nothing else.

### What sync owns

Sync makes what it owns match this repository and `config.json`, and touches
nothing else. It owns two kinds of items:

- whole files: instructions, every file of a skill, agents, the Codex and
  Cursor hook files, `bin/` scripts, the Jira login autostart entry
- entries inside a file that belongs to a tool: the `hooks` key in
  `~/.claude/settings.json`, and each Jira server in the six MCP files

Outside the home folder it owns only the foblet modules it marked, described
under `config.defaults.json` above; `state.json` does not list them.

`~/.config/agent-config/state.json` lists every item sync installed, with a
hash of what it wrote. An item on disk is clean when it equals what sync wants
to install, or when its hash equals the recorded one. One rule covers every
item:

- Sync creates, replaces, and deletes clean items freely, with no flag and no
  backup. An item is deleted when it is recorded but no longer wanted: its
  source was removed, a file was removed from its skill, its `harness` changed,
  or `config.json` disabled it. Emptied skill folders go with it.
- An item that is not clean was written or changed by someone else. Sync
  refuses to replace or delete it without `--replace-existing`, and saves it
  under `~/.config/agent-config/backups/<timestamp>/` first. A symlink where a
  file belongs is never clean. A directory there always blocks.
- Anything that is neither wanted nor recorded is never looked at.
- One blocked item stops the whole run before any write.

A file that holds entries is never blocked as a whole, and is backed up every
time sync rewrites it, because the rest of it is not in git. If it is a
symlink, sync follows it. Sync reads it again right before writing and stops if
a tool changed it in the meantime; run sync again.

The state file is written last. After an interrupted run, the next run finds
the written items equal to what it wants and records them. On the first run
with no state file, installed items that already match are recorded without a
flag. `--check` returns 1 while the state file is out of date.

Install into the real home folder only when the user asks. When you test a
change to sync, always pass a temporary `--home` folder.

To run the tests:

```
python -m unittest discover -s tests -v
```

The tests copy this repository into a temporary folder and empty the
instruction and skill files first. So they test the script, not my real
preferences.

## Rules for this repository

- Preferences that apply to every tool go in `common.md`. Anything that only
  one tool needs goes in that tool's file.
- Never copy credentials, session files, or plugin caches into this repository.
  Jira URLs belong in gitignored `config.json`, not in `config.defaults.json` or docs.
