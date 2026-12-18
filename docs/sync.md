# How sync installs files

Run `./sync` to preview changes and `./sync --apply` to install them.
See [sync commands](configuration.md#sync-commands) for all modes.

## Install paths

Paths are relative to the selected home directory. Antigravity uses the key
`gemini`. The [T3 Code setup](../SETUP.md#t3-code-antigravity) links its
provider folders separately.

| Tool | Instructions | Skills | Agents | Hooks | MCP |
| --- | --- | --- | --- | --- | --- |
| `claude-code` | `~/.claude/CLAUDE.md` | `~/.claude/skills/` | `~/.claude/agents/` | `~/.claude/settings.json` | `~/.claude.json` (`mcpServers`) |
| `codex` | `~/.codex/AGENTS.md` | `~/.codex/skills/` | `~/.codex/agents/` | `~/.codex/hooks.json` | `~/.codex/config.toml` (`mcp_servers`) |
| `grok` | `~/.grok/AGENTS.md` | `~/.grok/skills/` | `~/.grok/agents/` | `~/.grok/hooks/agent-config.json` | `~/.grok/config.toml` (`mcp_servers`) |
| `opencode` | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/skill/` | `~/.config/opencode/agent/` | `~/.config/opencode/plugin/agent-config-hooks.js` | `~/.config/opencode/opencode.json` (`mcp`) |
| `cursor` | `~/.cursor/rules/agent-config.mdc` | `~/.cursor/skills/` | `~/.cursor/agents/` | `~/.cursor/hooks.json` | `~/.cursor/mcp.json` (`mcpServers`) |
| `gemini` | `~/.gemini/config/AGENTS.md` | `~/.gemini/config/skills/` | `~/.gemini/config/agents/` | `~/.gemini/config/hooks.json` | `~/.gemini/config/mcp_config.json` (`mcpServers`) |
| `agents` (only through `harness`) | none | `~/.agents/skills/` | none | none | none |

Change tool paths in `TOOLS` and `SKILL_DESTINATIONS` in
[common.py](../sync_lib/common.py). The MCP paths live in `MCP_JSON` and
`MCP_TOML` in [mcp.py](../sync_lib/mcp.py).

[desired.py](../sync_lib/desired.py) builds the list of files and entries.

- Sync joins the shared instructions and each tool's instructions in that
  order. It skips an empty result and adds the rules header for Cursor.
- Sync writes [agent selections](configuration.md#choose-the-verification-recorder)
  to `~/.config/agent-config/agents.json` and fills in
  [settings markers](configuration.md#markdown-markers) in matching native
  agent definitions. Agents without a provider install for every tool with a definition.
- Each [skill](configuration.md#adding-a-skill) includes its whole folder.
  Sync renders markers in Markdown and preserves executable bits on scripts.
  It also installs every file directly under `bin/` as an executable in
  `~/.local/bin/`.
- [Hooks](configuration.md#hooks) use the tool's own file format. Claude
  Code shares its settings file with other features.
- [Jira](jira.md) can add MCP servers, a list of instances and a desktop
  login entry. With foblet it can also manage system modules.

## What sync owns

Sync records the hashes of installed files and individual entries in
`~/.config/agent-config/state.json`. The distinction matters when a tool
keeps other settings in the same file.

| What sync manages | What it can replace or remove |
|---|---|
| Whole files | Instructions, skill files, agents, `~/.config/agent-config/agents.json`, scripts, hook files and plugins except Claude Code's settings file, `~/.config/agent-config/jira-urls` and `~/.config/autostart/jira-vault-unlock.desktop` |
| Entries in shared files | Only the `hooks` key in Claude Code's `settings.json` and the Jira server entries in each tool's MCP configuration |
| System modules | Only [foblet modules marked by sync](jira.md#module-updates). These use a marker in the module file instead of the home directory's state file. |

### How sync decides what to change

[state.py](../sync_lib/state.py) compares each desired or previously recorded
item with the installed copy.

- If it already matches the desired value, sync records it without rewriting
  it. This works even on the first install, including for Claude Code hooks.
- If the installed value still matches the recorded hash, sync can update or
  remove it. Disabling an item, deleting its source or changing a skill's
  destinations removes obsolete copies. Sync prunes empty skill directories.
- If the value differs from both, sync blocks the run. Review the preview
  before using `--apply --replace-existing`. That option saves the previous
  contents under `~/.config/agent-config/backups/<timestamp>/` first.
- A symlink in place of a managed whole file requires `--replace-existing`.
  Sync backs up the link and replaces the link itself. A directory in place
  of a file always blocks the run.

### Shared files

[entries.py](../sync_lib/entries.py) follows symlinks to shared files.
It backs up the entire existing file before each rewrite, even when the
managed entry still matches its recorded hash. Sync checks for changes
again before writing. If a tool changed the file, sync stops. Preview again
before retrying.

For Codex and Grok, sync edits TOML by line and parses the result to check
that unrelated settings stayed intact. If it cannot safely change an inline
or dotted Jira definition, use a separate `[mcp_servers.<name>]` table.

## Failures and recovery

Sync checks for blocked destinations and renders shared files before applying
changes. A conflict at this stage leaves the installation untouched.
An error during installation can leave earlier changes in place. In
particular, [foblet module updates](jira.md#module-updates) run before any
home directory writes.

Sync writes the state file last. After an interruption, preview again.
The next apply records items that already match and finishes pending work.
`--check` returns 1 while the state file needs updating, even when the
installed content already matches.
