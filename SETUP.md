# Setup

`./sync` copies files. This file is the extra machine setup those tools need
after that. Add a section when something new needs steps beyond `./sync`.

## Jira MCP

`mcp-atlassian-start` runs the Jira MCP server. It gets the Jira login in one of
two ways, set for each Jira instance in `config.json`:

- **Bitwarden**, the default. The login is read from Bitwarden once and saved in
  a file only the user can open.
- **foblet**, with `"foblet": true` on the instance. foblet is a background
  service that runs as its own Linux user and holds the logins. Agents can use
  Jira but cannot read the login. That instance uses no Bitwarden.

Both ways need systemd and these commands installed: `uvx`, `bwrap`
(bubblewrap), `python3`, `systemd-run`, and `systemctl`. `mcp-atlassian-start`
stops with a message naming any that is missing.

The Jira programs keep running between agent sessions. After an update of this
repository they still run the old scripts. Run
`systemctl --user stop 'jira-mcp-*.service'` after `./sync --apply`, or reboot.
They start again by themselves on the next use.

### With Bitwarden (the default)

Also needs `bw` (Bitwarden CLI, already logged in with `bw login`). Desktop
unlock also needs `zenity` and `setpriv`.

1. If `config.json` is missing, create it containing `{}`.
2. Ask for each Jira URL unless the user already gave it. Add each instance
   only to `config.json`, as
   `{"mcp": {"jira": {"instances": {"<key>": {"url": "<Jira URL>"}}}}}`, and
   keep any settings already there. Do not commit that file. Do not
   create or rename Bitwarden items. Do not run `bw login`.
3. `./sync --apply --replace-existing`
4. One-time: `session-unlock` (or T3 secret prompt:
   `SSH_KEY_PASSPHRASE=... github-ssh-unlock` and
   `BW_PASSWORD=... mcp-atlassian-start --unlock`).
   That writes an unencrypted `~/.ssh/github` (0600) and
   `~/.config/agent-config/jira-creds.json` (0600, Jira and gate logins only).
   After that, a reboot needs no command and no prompt. Bitwarden stays locked.
5. When an instance sets `"gate": true`, the user adds a Bitwarden login whose
   URI is that Jira URL plus `/auth-gate`. Its username is the Authentik
   username and its password an Authentik app password, not the Jira account.
   When Authentik no longer sits in front of Jira, set `"gate": false` and run
   `./sync --apply` again.

### With foblet

Needs foblet installed and running. There is no `bw`, no unlock step, and no
login prompt. It works for a self-hosted Jira and for Jira Cloud.

1. foblet must offer a local address for the Jira URL. That is a block in
   `/etc/foblet/foblet.toml` whose `upstream` is the Jira URL:

   ```toml
   [address.jira]
   upstream = "<Jira URL>"
   port = 7411
   login = "session"
   session_login = "/rest/auth/1/session"
   session_ended = "X-AUSERNAME: anonymous"
   gate = "basic"
   ```

   That example is a self-hosted Jira behind Authentik. foblet knows nothing
   about Jira or Authentik: the block tells it where Jira's login is, which
   header Jira puts on the answer when the session has ended, and that a second
   login sits in front. For a self-hosted Jira with nothing in front, leave out
   the `gate` line. For Jira Cloud the block is:

   ```toml
   [address.jira-cloud]
   upstream = "https://<site>.atlassian.net"
   port = 7412
   login = "basic"
   ```

   Whoever has root on the machine does this part, as foblet's README says:
   writes the block, saves the login in foblet, and runs `sudo foblet apply`.
   For Jira Cloud the login is the Atlassian account's email as the username
   and an API token as the secret. In Passbolt that is an item whose URI is the
   Cloud address. If the block is missing, stop and tell the user. Do not edit
   that file and do not run `sudo foblet`.

   foblet must be new enough to serve as a proxy for its upstream. With an
   older one, every Jira call fails and foblet's answer says
   `a local address is for programs, not for pages in a browser`.
   If `foblet status` says that the login failed with 403, Jira wants a
   CAPTCHA after too many failed logins: the user logs in to Jira once in a
   browser.
2. If `config.json` is missing, create it containing `{}`. Add the instance
   with `"foblet": true`, and keep any settings already there:
   `{"mcp": {"jira": {"instances": {"<key>": {"url": "<Jira URL>", "foblet": true}}}}}`.
   `url` must be the same as the block's `upstream`. Upper and lower case and a
   `/` at the end do not matter. Do not repeat the port: `mcp-atlassian-start`
   reads it from foblet's file. `gate` is ignored for this instance, because
   foblet's own file says whether a login sits in front of Jira.
3. `./sync --apply --replace-existing`
4. Check that foblet's address is found:
   `mcp-atlassian-start <Jira URL> --foblet < /dev/null`. It prints nothing
   when the address is there and answers. Otherwise it prints one line that
   says what is missing: foblet is not installed, foblet is not running, or
   foblet has no address for that URL. The first run also downloads
   `mcp-atlassian`. If it prints `Jira MCP daemon did not start`, run it again.
   This does not log in to Jira. To check the login too, read one Jira issue in
   a new agent session.

### Switch an instance

To foblet: add `"foblet": true` to the instance and run `./sync --apply`. When
no instance uses Bitwarden any more, sync also removes the login autostart
entry. The instance's old login is still on the machine, where an agent can read
it. Remove it right after the switch, in this order:

1. Close the agent sessions that were open before the switch. They still use
   the old way and would load the old login again.
2. Delete the copy on disk. When no instance uses Bitwarden any more:

   ```
   rm ~/.config/agent-config/jira-creds.json
   ```

   When another instance still uses Bitwarden, delete only this instance's
   two entries. `<Jira URL>` is the URL exactly as `config.json` has it.
   `<gate URL>` is the same URL without a `/` at the end, plus `/auth-gate`:

   ```
   f=~/.config/agent-config/jira-creds.json
   (umask 177 && jq 'del(.["<Jira URL>"], .["<gate URL>"])' "$f" > "$f.new") && mv "$f.new" "$f"
   ```
3. Stop the programs that hold logins in memory. They start again by themselves
   on the next use, without the deleted login:

   ```
   systemctl --user stop jira-cred-agent.service 'jira-mcp-*.service'
   ```

Back to Bitwarden: remove `"foblet": true` and run `./sync --apply`. If
`~/.config/agent-config/jira-creds.json` is gone, do step 4 of the Bitwarden
steps again.

## Peer review

`peer-review`'s `claude` reviewer runs in Claude Code's sandbox. On Linux that
needs `bwrap` (package `bubblewrap`) and `socat`; without them Claude refuses
to start. The command also needs `jq`; without it the command stops before
Claude starts. The `cursor-grok` reviewer needs `jq` to read its report; Cursor
brings its own sandbox.

## T3 Code Antigravity

T3 Code runs Antigravity against its own
`~/.t3/userdata/providers/antigravity/<hash>/config/` folder and currently
symlinks only `skills` from `~/.gemini/config/`. After `./sync --apply`, run
`./sync-t3-gemini` to symlink `AGENTS.md`, `hooks.json`, `mcp_config.json`, and
`agents` into T3 Code's Antigravity config folder(s).

## Android verification

A project verification skill drives an Android app with Maestro through
`bin/maestro.sh`, which downloads the Maestro version it needs by itself. The
machine needs:

1. Java 17 or newer: `java -version`.
2. `socat`: `sudo apt install socat`.
3. Unprivileged user namespaces. Check: `unshare --user --map-root-user --net true && echo ok`.
   On Ubuntu 24.04 and later this fails by default. Allow them with
   `sudo sysctl kernel.apparmor_restrict_unprivileged_userns=0`, and keep it after
   a reboot with
   `echo kernel.apparmor_restrict_unprivileged_userns=0 | sudo tee /etc/sysctl.d/60-userns.conf`.
4. The Android SDK with an emulator and a system image, as the project's
   verification skill says.

## Stacked PRs

Needs `gh` installed and logged in (`gh auth login`).

1. Once: `gh extension install github/gh-stack`
2. Check it: `gh stack --version`

## Codex hooks

Codex skips local hooks in `~/.codex/hooks.json` until you trust them. After `./sync --apply` installs or updates a hook, run `/hooks` in Codex (or open Codex Desktop settings) and approve the hook.
