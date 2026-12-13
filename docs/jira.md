# How Jira access works

Follow [Jira setup](../SETUP.md#jira-mcp) to configure a machine. Each
instance uses either Bitwarden through MCP or the `foblet-jira` skill.
Both can run on the same machine for different instances.

## Instance settings

Put instances in `mcp.jira.instances` in the gitignored `config.json`.
Leave the shipped object empty. [jira.py](../sync_lib/jira.py) validates
each instance and decides how to install it.

- The key starts with a letter and contains only ASCII letters, digits,
  underscores and hyphens.
- `url` identifies the Jira instance.
- `gate` names the Authentik login in the password manager. Use a single
  printable line without surrounding whitespace or `://`. Omit it or use
  `false` for direct access.
- `foblet` defaults to `false`. Set it to `true` to use foblet for this
  instance.

## Bitwarden and MCP

One Bitwarden instance gets the MCP server name `jira`. With two or more,
each server uses its instance key. Sync leaves unrelated servers intact.
If there are no desired or previously recorded Jira entries, sync skips the
MCP files entirely.

Each server runs `mcp-atlassian-start` with the instance URL and, when
configured, `--gate <name>`. The [MCP configuration](../sync_lib/mcp.py)
contains no passwords. It passes `DISPLAY`, `DBUS_SESSION_BUS_ADDRESS` and
`XDG_RUNTIME_DIR` from the shell or their defaults so the launcher can open
the Bitwarden prompt.

| Tool | Server format |
|---|---|
| Claude Code, Cursor, Antigravity | JSON with `command`, `args` and `env` |
| Codex, Grok | TOML table `[mcp_servers.<name>]` with `startup_timeout_sec = 180` |
| OpenCode | JSON with `type: local`, a command array and `environment` |

### Desktop login and startup

Sync writes one URL per line to `~/.config/agent-config/jira-urls`, followed
by a tab and the gate name when configured. It also installs
`~/.config/autostart/jira-vault-unlock.desktop`. Desktops without XDG
autostart need `mcp-atlassian-start --unlock` in their startup configuration.

At login, the launcher briefly unlocks Bitwarden to fetch the configured
logins and starts the MCP daemons. The systemd user service
`jira-cred-agent` caches those logins in memory and serves them over a
private Unix socket with mode `0600` in `XDG_RUNTIME_DIR`. Stopping this
service clears its cache. Each MCP daemon has its own `jira-mcp-<hash>`
user service.

### From the coding tool to Jira

[mcp-atlassian-start](../bin/mcp-atlassian-start) bridges the tool's stdio
connection to a persistent HTTP daemon. Each thread reuses the running
daemon. It listens on `127.0.0.1` with a random secret path stored in a
mode `0600` state file under `XDG_RUNTIME_DIR`. A sandboxed session uses the
address for `host.docker.internal` in its own `/etc/hosts` to reach the host.

The daemon runs a pinned version of `mcp-atlassian` through `uvx` inside
bubblewrap. The sandbox mounts a temporary home and exposes the required
uv executables, data and cache. The attachment staging folder
`~/.mcp-atlassian/files` is mounted read-only and exposed as
`MCP_ATLASSIAN_FILES_DIR`.

### Authentik

When Authentik consumes the Authorization header, the launcher starts
[jira-gate-proxy](../bin/jira-gate-proxy). The gate's Bitwarden item holds
the Authentik username and app password. Lookup uses the name without
regard to case. Duplicate matches stop the launcher.

The proxy sends the gate login in the header, signs in to Jira on the first
request and keeps the Jira session cookie. The MCP server receives a random
session token and talks only to the proxy. The proxy points attachment URLs
back at itself so downloads use the configured server address. The launcher
restores Jira URLs in links returned to the coding tool.

## Foblet

For a foblet instance, agents call `foblet jira --url <url>`. Sync omits the
instance from MCP and desktop login. The `{{jira.foblet}}` marker in skill
Markdown expands to the configured URLs separated by commas. A skill with
this marker in `SKILL.md` installs only when at least one instance uses foblet.

Use HTTPS with a hostname and an optional path. A port must be between 1
and 65535 without leading zeros. Use valid percent escapes. The URL cannot
contain credentials, a query, a fragment, spaces, apostrophes, control or
non-ASCII characters, or `.` and `..` path segments.

With a gate, sync creates a Basic authentication module named
`<lowercase-instance-key>-gate`. Foblet sends that login on every request
to the host. A gated instance must have its own host among foblet instances.
Jira Cloud needs the same header for its API token, so sync rejects a gate
there. Two keys cannot produce the same module name.

### Module updates

Only a real-home run checks for the official `jira` module when foblet is
configured, manages system modules or stops services. A temporary
`--home` still validates settings and renders skills.

Sync recognizes its modules by the first line of each file. An unmarked
module with a required name blocks installation. On apply, sync removes
obsolete and changed modules before adding any, because two modules cannot
claim the same host. It uses `sudo foblet module rm` and runs
`foblet module add` as root from a directory only root can write.
With `SUDO_ASKPASS` set, sync uses `sudo -A`.

If an add fails, sync attempts to remove that module so the next run can
retry. Earlier module operations can still have taken effect. A failure
here stops sync before it updates files in the home directory.

If a newly configured foblet URL still appears in `jira-urls`, sync stops
`jira-cred-agent` and the `jira-mcp-*` services to clear cached logins.
Remaining Bitwarden instances unlock again on demand. When the last one
goes away, sync removes the URL list and desktop login entry.
