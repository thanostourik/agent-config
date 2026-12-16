# Optional setup

Start with the [base installation](README.md#install). Follow only the sections
you need. Run repository commands from the root of this checkout.

## Jira

To read and update issues, [set up Jira](docs/jira.md#setup) for each site.
Choose Bitwarden or foblet, configure any Authentik login, then sync.
Ask your agent which account is signed in to each Jira site.

## Peer review

Put `~/.local/bin` on your `PATH`. For local reviews, install Git and sign in
to the CLI for each reviewer you use.

| Reviewer | Requirements |
|---|---|
| Claude | `claude`, plus `bwrap` (bubblewrap) and `socat` on Linux |
| Codex | `codex` |
| Cursor Grok | `cursor-agent` |
| Grok | `grok` newer than 1.0.66 |
| Gemini | Delegate through Antigravity directly or in T3 Code |

Run `peer-review --help` to check the installation. To check a reviewer,
[run a single review](docs/skills.md#run-a-single-peer-review) in a project.

## GitHub pull requests

For `modernize` and `squash-merge-pr`, install Git, GitHub CLI (`gh`) and `jq`.
Run `gh auth login` if needed. Check with `gh auth status` and `jq --version`.

For stacked PRs, install the extension once with
`gh extension install github/gh-stack`. Check with `gh stack --version`.

## Draftie

To share HTML drafts, install Node.js with `npx` and run `npx draftie auth login`
yourself. Run `npx draftie list` to check access without uploading anything.

## Codex hooks

After sync installs or updates a hook, run `/hooks` in Codex or open the hook
settings in Codex Desktop. Review the commands from `~/.codex/hooks.json`
and approve the ones you trust. Check that Codex shows them as trusted.

## T3 Code Antigravity

T3 Code links skills from `~/.gemini/config/` automatically. Once you have an
Antigravity provider in T3 Code, run `./sync-t3-gemini` to link the remaining
items that sync installed (`AGENTS.md`, `hooks.json`, `mcp_config.json` and
`agents`). Run it again when you add a provider or a new item.

Each link should print `LINK` or `OK`. If you see `SKIP`, inspect the existing
file or link at the reported path. The script leaves it in place.

## Mobile releases

The `setup-mobile-releases` skill needs Node.js 22 or newer, Git and the app's package
manager. A machine that releases an app also needs the GitHub CLI, signed in with
`gh auth login`, and an Expo account. iOS needs a paid Apple Developer account. The skill
lists the sign-in and account steps for the app it sets up.

## Android verification

For projects that use Maestro on Linux, install Java 17 or newer, `socat` and
the Android SDK with the emulator and system image the project specifies.
The project's `bin/maestro.sh` downloads Maestro on first use.

Check the Java version, required commands and permission to create a private
network namespace. The last command should print `ok`.

```sh
java -version
command -v socat ip curl unzip flock sha256sum
unshare --user --map-root-user --net true && echo ok
```

If Ubuntu blocks the namespace check, review
[Ubuntu's AppArmor guidance](https://documentation.ubuntu.com/release-notes/24.04/#unprivileged-user-namespace-restrictions)
with the machine owner. Prefer an application-specific profile. Disabling
the restriction affects every program on the machine and weakens protection
against kernel exploits. Get explicit approval before changing that policy.
