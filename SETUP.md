# Setup

`./sync --apply` installs the files. This guide covers extra machine setup.

## Jira MCP

Needs a Linux desktop session with systemd and these commands installed: `bw`
(Bitwarden CLI, already logged in with `bw login`), `uvx`, `bwrap` (bubblewrap),
`zenity`, `python3`, `setpriv`, `systemd-run`, and `systemctl`.
If any of these are missing, `mcp-atlassian-start` stops and tells you which one.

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
5. When Authentik sits in front of Jira, set `"gate"` on the instance to
   the name of the user's Authentik gate login, for example
   `"gate": "Company Authentik Gate"`. The user keeps one Bitwarden login with
   that name and no URI, since the same gate sits in front of every service.
   Its username is the Authentik username and its password is an Authentik app
   password, not the Jira account.
   When Authentik no longer sits in front of Jira, set `"gate": false` and run
   `./sync --apply` again.

### With foblet

An instance with `"foblet": true` gets no MCP server and needs none of the commands above.
Agents use it through the `foblet-jira` skill, which runs `foblet jira --url <Jira URL>`.
foblet holds the login, so agents can use it but never read it.

foblet `v0.1.0-rc.2` or newer must be installed and hold the logins: the Jira login under the
Jira URL, and (when `"gate"` is set) the Authentik login under the `"gate"` name.
The sandbox and desktop setups install it.

1. Add `"foblet": true` to the instance in `config.json`, for example
   `{"mcp": {"jira": {"instances": {"<key>": {"url": "<Jira URL>", "foblet": true}}}}}`.
2. `./sync --apply`. When it installs or removes foblet's sign-in module it runs `sudo`, which
   asks for the password in a terminal. With no terminal, set `SUDO_ASKPASS` to a program that
   prints the password; in T3 Code, get the password with `request_secret` and
   `delivery: "file"`, and point `SUDO_ASKPASS` at a script that prints that file. Inside a
   sandboxed session `sudo` does not work. Run that sync on the machine itself.
   If `sudo` fails, sync stops before writing to the home directory. Earlier
   [module updates](docs/jira.md#module-updates) may already have taken effect.
3. Restart the coding tools.

Sync then does the rest:

- It installs the `foblet-jira` skill with the URL and removes the instance's MCP server.
- With a `"gate"`, it installs the foblet module `<key in lower case>-gate`, which sends the
  Authentik login with every request to that Jira's host. It removes the module again when the
  instance drops `"gate"` or `"foblet"`, is renamed or removed, or Jira is turned off. Gate works
  only on a self-hosted Jira: sync refuses it on Jira Cloud.
- When an instance moves from Bitwarden to foblet, it stops `jira-cred-agent` and `jira-mcp-*`,
  so Bitwarden's copy of that login does not stay in memory. Instances that still use
  Bitwarden unlock again on their next use. When none is left, sync also removes the
  `jira-urls` file and the login autostart entry.
- It stops before changing anything if the installed foblet does not have the `jira` module.

To switch back to Bitwarden, remove `"foblet": true` and follow steps 3 to 5 of the Bitwarden
setup at the top of this section.

## Peer review

Sync installs `peer-review` in `~/.local/bin/`. Put that directory on your
`PATH`. Local reviews need Python 3, Git and the selected CLI installed and
signed in (`codex`, `claude`, `cursor-agent` or `grok` newer than 1.0.66).
On Linux the Claude sandbox also needs `bwrap` (package `bubblewrap`) and
`socat`. Gemini requires Antigravity, either directly or through T3 Code.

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
