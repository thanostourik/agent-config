# Setup

`./sync` copies files. This file is the extra machine setup those tools need
after that. Add a section when something new needs steps beyond `./sync`.

## Jira MCP

Needs a Linux desktop session with systemd and these commands installed: `bw`
(Bitwarden CLI, already logged in with `bw login`), `uvx`, `bwrap` (bubblewrap),
`zenity`, `python3`, `setpriv`, `systemd-run`, and `systemctl`.
`mcp-atlassian-start` stops with a message naming any that is missing.

1. If `config.json` is missing, create it containing `{}`.
2. Ask for each Jira URL unless the user already gave it. Add each instance
   only to `config.json`, as
   `{"mcp": {"jira": {"instances": {"<key>": {"url": "<Jira URL>"}}}}}`, and
   keep any settings already there. Do not commit that file. Do not
   create or rename Bitwarden items. Do not run `bw login`.
3. `./sync --apply --replace-existing`
4. Tell the user to log out and in again, or run
   `~/.local/bin/mcp-atlassian-start --unlock`, so the Jira logins are cached in
   `jira-cred-agent` and the persistent sandboxed `mcp-atlassian` daemon is
   warm before the first thread (Bitwarden locks again immediately afterward).
   Then restart the coding tools.
5. When an instance sets `"gate": true`, the user adds a Bitwarden login whose
   URI is that Jira URL plus `/auth-gate`. Its username is the Authentik
   username and its password an Authentik app password, not the Jira account.
   When Authentik no longer sits in front of Jira, set `"gate": false` and run
   `./sync --apply` again.

### With foblet

An instance with `"foblet": true` gets no MCP server and needs none of the commands above.
Agents use it through the `foblet-jira` skill, which runs `foblet jira --url <Jira URL>`.
foblet holds the login, so agents can use it but never read it.

1. Install foblet `v0.1.0-rc.2` or newer, as its README says, and connect it to the password
   manager. `foblet status` must show no problem.
2. The password manager holds the Jira login as an item whose URI is the Jira URL. For Jira
   Cloud (`*.atlassian.net`) its username is the account's email and its password an API
   token.
3. Add `"foblet": true` to the instance in `config.json`, for example
   `{"mcp": {"jira": {"instances": {"<key>": {"url": "<Jira URL>", "foblet": true}}}}}`. The
   URL must be `https://<host>` or `https://<host>/<path>`.
4. `./sync --apply`. Sync installs the `foblet-jira` skill with the URL, and removes the
   instance's MCP server. When no instance uses Bitwarden any more, it also removes the
   `jira-urls` file and the login autostart entry.
5. When the instance also sets `"gate": true`, sync writes the module file
   `~/.config/agent-config/foblet-modules/<key>-gate.toml` (the key in lower case). It tells
   foblet to send the Authentik login with every request to that Jira's host. Agents can write
   to that folder, and a changed file could send a login elsewhere, so the user copies it where
   only root can write, reads that copy, and installs that copy:

   ```sh
   copy=$(sudo mktemp -d)/<key>-gate.toml
   sudo cp ~/.config/agent-config/foblet-modules/<key>-gate.toml "$copy"
   sudo cat "$copy"
   ```

   It must say exactly this, with the Jira URL's host in lower case and without `:443`, and the
   Jira URL without a slash at the end:

   ```toml
   [front]
   hosts = ["<host>"]
   login = "<Jira URL>/auth-gate"
   type = "basic"
   ```

   Only then:

   ```sh
   sudo foblet module add "$copy"
   ```

   The password manager holds the Authentik login as an item whose URI is the Jira URL plus
   `/auth-gate`, as with Bitwarden. Copy, read and add the file again whenever sync changes it. When sync deletes the file (the instance drops `"gate"` or `"foblet"`, is renamed
   or removed, or Jira is turned off), run `sudo foblet module rm <old key>-gate`. After a
   rename, do that before you add the new file: foblet takes one module per host. If an agent
   used the Jira before the module was in, foblet pauses that Jira's login for up to an hour;
   `sudo systemctl restart foblet` ends the pause. Gate works
   only on a self-hosted Jira: sync refuses it on Jira Cloud.
6. If the instance used Bitwarden before, its login is still cached where agents can read it.
   Clear it with `systemctl --user stop jira-cred-agent 'jira-mcp-*.service'`. The instances
   that still use Bitwarden start them again on their next use, after
   `~/.local/bin/mcp-atlassian-start --unlock`.
7. Restart the coding tools.

To switch back to Bitwarden, remove `"foblet": true`, follow steps 3 to 5 of the Bitwarden
setup at the top of this section, and remove the module with
`sudo foblet module rm <key>-gate` if it had one.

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
