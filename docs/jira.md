# Jira access

## Setup

Choose how agents access each site. You can use both methods on the same machine.

| | Bitwarden (default) | [foblet](https://github.com/thanostourik/foblet) |
|---|---|---|
| How agents work | Jira MCP server | `foblet-jira` skill and `foblet jira` |
| Who can read the login | Processes running as your user, including agents | The foblet service, running as a separate Linux user |

### Prepare the logins

**Bitwarden with MCP** needs a Linux desktop session with systemd. Install `bw`, `uvx`,
`bwrap` (bubblewrap), `zenity`, `python3`, `setpriv`, `systemd-run` and `systemctl`.
Sign in with `bw login`. In the Bitwarden web app, choose **Add → Login**
for each Jira site, or edit its existing login. Give it any name and set
**URI** to the site's `url` in `config.json`, including any path.

| Jira site | Username | Password |
|---|---|---|
| Self-hosted | Jira username | Jira password |
| Jira Cloud | Atlassian account email | [Atlassian API token](https://support.atlassian.com/atlassian-account/docs/manage-api-tokens-for-your-atlassian-account/) without scopes |

Select **Save**. Keep the credentials out of `config.json`.

**Foblet** needs version `v0.1.0-rc.2` or newer with the `jira` module.
Check with `foblet module list`. Store the Jira login under the site's HTTPS URL
in the password manager connected to foblet. You can skip the Bitwarden steps
if all sites use foblet.

**If Authentik protects the site**, save a separate login with the Authentik
username and app password. Give it a unique name, such as `Example Gate`.
In Bitwarden, leave its URI empty. For foblet, check the
[host restrictions](#foblet) before adding a gate.

If an agent helps, give it the site URLs and any gate names. Handle sign-in
and changes to saved logins yourself.

### Configure the sites

Create `config.json` in the repository root or merge the entries into your
existing settings. Keep the file out of Git. This example uses Bitwarden
behind Authentik for one site and foblet for another.

```json
{
  "mcp": {
    "jira": {
      "instances": {
        "work": { "url": "https://jira.example.com", "gate": "Example Gate" },
        "team": { "url": "https://team.example.com", "foblet": true }
      }
    }
  }
}
```

Keep only the sites you use. Omit `gate` for direct access. To switch methods,
prepare the new login, add or remove `"foblet": true`, then repeat the steps below.

### Apply and check access

1. Run `./sync` and review the preview. Resolve any
   [conflicts](sync.md#what-sync-owns) before continuing.
2. If the preview lists foblet module changes, use a terminal on the host
   machine. These changes require `sudo`, which is unavailable inside a
   TourikOS session. For setup without a terminal, see [module updates](#module-updates).
3. Run `./sync --apply`.
4. For Bitwarden sites, run `~/.local/bin/mcp-atlassian-start --unlock` or
   log out and back in on a desktop with XDG autostart. Enter your master
   password when prompted. The launcher locks Bitwarden again after fetching
   the logins.
5. Restart your coding tools. Ask your agent “Which account am I using on
   `https://jira.example.com`? Check with Jira.” Use each site's URL and
   confirm that Jira returns the account you expect.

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
mode `0600` state file under `XDG_RUNTIME_DIR`. A TourikOS session uses the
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

Without a terminal, set `SUDO_ASKPASS` to a helper that supplies the password.
Sync then uses `sudo -A`. In T3 Code, the agent can use `request_secret` with
`delivery: "file"` and point `SUDO_ASKPASS` at a helper that prints that file.

If an add fails, sync attempts to remove that module so the next run can
retry. Earlier module operations can still have taken effect. A failure
here stops sync before it updates files in the home directory.

If a newly configured foblet URL still appears in `jira-urls`, sync stops
`jira-cred-agent` and the `jira-mcp-*` services to clear cached logins.
Remaining Bitwarden instances unlock again on demand. When the last one
goes away, sync removes the URL list and desktop login entry.
