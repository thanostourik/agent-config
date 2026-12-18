# Configuration

## Sync commands

```
./sync                                # show what would change, write nothing
./sync --check                        # same, but exit 1 when changes are pending
./sync --apply                        # make each tool's config folder match this repository
./sync --apply --replace-existing     # also replace files sync did not write, after a backup
./sync --clean-backups                # delete the backups sync has saved
./sync --home /tmp/test --apply       # install into another folder, for testing
```

`--check` exits with 0 when everything matches, 1 when changes are pending
and 2 for a blocked destination or file error. See [what sync owns](sync.md#what-sync-owns)
before replacing existing files or entries.

## Settings

The shipped settings are in `config.defaults.json`. Put personal overrides
in `config.json` next to it, then run `./sync --apply`. Git ignores `config.json`.
Sync merges objects key by key. Lists and other values replace the shipped
value in full. Missing switches default to enabled.

### Turn something off

Set `enabled` to `false` under `skills`, `agents`, `hooks`, or `mcp` (for `jira`). The key
is the skill's folder name, or the agent's or hook's file name without the extension. The
next `./sync --apply` removes it from every tool.

```json
{ "skills": { "bro": { "enabled": false } } }
```

### Models and effort

Edit `config.json` beside [config.defaults.json](../config.defaults.json).
Merge these keys into your existing settings. Keep any unrelated keys.

```json
{
  "default_provider": "codex",
  "providers": {
    "codex": { "model": "gpt-6.3-astra", "effort": "high" },
    "claude": { "model": "claude-opus-5-5", "effort": "high" }
  },
  "skills": {
    "depatch": {
      "defaults": { "provider": "claude", "model": "claude-sonnet-5-5", "effort": "medium" }
    }
  },
  "agents": {
    "verify-recorder": {
      "defaults": { "provider": "codex", "model": "gpt-6.2-sol", "effort": "medium" }
    }
  }
}
```

| What runs with this example | Provider | Model | Effort |
| --- | --- | --- | --- |
| Global default | Codex | GPT-6.3 Astra | high |
| `depatch` blind review | Claude | Sonnet 5.5 | medium |
| Verification planners, recorders and repairs | Codex | GPT-6.2 Sol | medium |
| `peer review with claude` | Claude | Opus 5.5 | high |

The two `defaults` objects take the same fields. The provider controls which
tool runs the task. The model and effort are optional.

- Set `"provider": "codex"` alone to use the shared Codex model and effort.
  Naming a provider replaces both shipped settings, even for the same provider.
- Set `"provider": "default"` to follow `default_provider`. Set it on both
  tasks to switch both with one global change.
- Set `"provider": "inherit"` to follow the current session. This is also the
  shipped value of `default_provider`.
- Set just `model` or `effort` to change that field for the existing selection.
- An explicit request wins for that run. For example, `depatch with codex`
  uses the Codex settings instead of the Claude model in the example.

Without personal settings, depatch follows the global default. Verification
ships with a Claude, Sonnet, medium override. Peer review selects multiple
providers from its [reviewer list](#change-a-skill-default). To customize one
named reviewer, set either field under
`skills.peer-review.defaults.providers.<provider>`. The same structure under
`skills.depatch.defaults.providers` customizes named depatch requests.

### Apply the settings

1. From the repository root run `./sync` to preview, then `./sync --apply`
   to install. Run `./sync --check` and expect `No changes needed.`
2. Restart your agent session. Check the selection in the installed
   `depatch/SKILL.md` under **Blind review** and the `verify-recorder` entry in
   `~/.config/agent-config/agents.json`. Sync generates both files.
3. For each existing project using older recorder instructions, open the project
   root in a new session and run `/maintain-project-verification-skill` once.
   New projects and later model changes need no upgrade.

Project verification reads the local selection when it launches a worker.
Machines without a synced selection inherit the session. Sync installs the
native Claude Code recorder only when Claude is selected. Other providers
run through T3, a matching native subagent or the selected provider's CLI.

### Change a skill default

Use `skills.<name>.defaults` for settings such as the Jira assignee, reviewer
order or review loop budget. A list replaces the whole shipped list.

```json
{
  "skills": {
    "peer-review": {
      "defaults": { "reviewers": ["codex", "claude", "gemini"] }
    },
    "peer-review-loop": {
      "defaults": {
        "round_budget": "3",
        "extended_round_budget": "5"
      }
    }
  }
}
```

Each reviewer must be a configured provider. Both skills use this ordered list.
By default the main agent runs the first two reviewers from other providers
in parallel. If one fails, the next takes its place, with the agent's own
provider last. An empty list disables automatic selection. The loop can stop
after one clean round. It extends the budget for serious security, data loss
or state management bugs.

When migrating older overrides, move each `codex_model` or `codex_effort` value to
`providers.codex.model` or `providers.codex.effort` as nested objects. Do the
same for the other providers, using `cursor-grok` for `cursor_grok`. Rename
`rounds` and `max_rounds` to `round_budget` and `extended_round_budget`.
Remove `deep_reviewers` and `fallback_reviewers`. To run Grok once, request
`peer review grok` separately.

### Jira

Add sites under `mcp.jira.instances` in `config.json`. See [Jira setup](jira.md#setup)
for a working example and [instance settings](jira.md#instance-settings) for each field.

## Hide agent work from clients

Some clients must not see that an agent worked on their code. Two actions would show it.
This repository calls them the restricted actions:

- adding attribution lines ("Filed by ... through ...") to PR descriptions;
- marking a PR ready for review when the work is finished and verified.

By default the agent does neither, in any repository. It leaves the attribution out and
leaves each PR as a draft for you to publish.

To allow both actions somewhere, add an entry to `allow.restricted` in `config.json`.
An entry is a GitHub owner, which covers all of that owner's repositories, or one
`owner/repo`. Upper and lower case do not matter.

```json
{ "allow": { "restricted": ["some-owner", "some-org/some-repo"] } }
```

Keep the shipped list empty. Sync accepts only `restricted` under `allow`
and rejects malformed entries. Run `./sync --apply` to write the list into
the installed instructions and skills that use the marker.

The agent reads the repository's name with `gh repo view --json nameWithOwner`. A
repository that is not on GitHub never allows the two actions.

If a client's repository must also stay free of agent files, see
[Companion QA repository](verification.md#companion-qa-repository).

## Adding a skill

Create a nonempty `skills/<name>/SKILL.md` and register the folder name under
`skills` in `config.defaults.json`. Sync skips folders without a populated
`SKILL.md`. It copies every file inside a selected skill, including nested
references and scripts. See the [editing rules](../AGENTS.md#editing-rules)
for documentation and executable permissions.

### Skill destinations

By default a skill installs for all six tools. To replace that list, put
`metadata.harness` in the opening frontmatter of `SKILL.md`.

```yaml
---
name: example
description: An example skill for two tools.
metadata:
  harness: "grok, opencode"
---
```

Use exactly two spaces before `harness`, double quotes and one comma-separated
line. The parser in [skills.py](../sync_lib/skills.py) accepts this specific
syntax. Unknown or repeated destinations stop sync.

The tool keys are `claude-code`, `codex`, `grok`, `opencode`, `cursor` and
`gemini` (Antigravity). The extra destination `agents` installs to
`~/.agents/skills/` only when explicitly listed.

### Markdown markers

Use `{{providers.claude.model}}` and `{{providers.claude.effort}}` in skill
Markdown for a named provider. Sync resolves each field from the
[local override or shared settings](#models-and-effort). The marker stays
the same when you add or remove an override. Other skill markers use
`{{defaults.<name>}}` for `skills.<skill>.defaults.<name>`. Dots select
nested objects.

Native agent definitions use `{{defaults.model}}` and `{{defaults.effort}}`.
The [agent provider](#models-and-effort) selects the tool
and supplies both fields unless overridden.

- Each key starts with a lowercase ASCII letter and uses lowercase letters,
  digits, underscores or hyphens.
- Use a nonempty single-line string without surrounding whitespace, `{{`
  or `}}`, or a list of such strings. Sync joins lists with a comma and a
  space. An empty list renders as `none`.
- Every marker needs a value. Sync rejects unused skill defaults even for
  disabled skills.

Two other markers use the same list formatting. `{{allow.restricted}}` works
in instructions and skill Markdown. It inserts the
[repository allowlist](#hide-agent-work-from-clients). `{{jira.foblet}}`
inserts [foblet instances](jira.md#foblet) in skill Markdown and controls
installation when used in `SKILL.md`. Malformed markers stop sync.

## Hooks

Register each new hook under `hooks` in `config.defaults.json` using its
filename without `.json`. A single switch controls that name across tools.
Sync warns about a stale setting so it can still remove obsolete copies.

### Shared hooks

Use `hooks/shared/<name>.json` to define a hook once for several tools.

```json
{
  "harness": "claude-code, cursor",
  "event": "after-edit",
  "command": "$HOME/.local/bin/example --hook",
  "timeout": 30
}
```

- `event` and a nonempty `command` are required. The events are `after-edit`,
  `before-command` and `before-read`. To support another event, add its
  mapping for each tool to `HOOK_EVENTS` in [hooks.py](../sync_lib/hooks.py).
- Omit `harness` for all six tools or list the tool keys to include. Unknown
  or repeated keys stop sync. The skill-only destination `agents` is invalid.
- The optional `timeout` is a whole number of seconds. Extra fields stop sync.

### Native hooks and installation

Use `hooks/<tool>/<name>.json` for a native hook. Map each event name to a
list of hook items in the tool's format. Omit the outer wrapper and
`harness`. A shared and a native hook cannot have the same name for the
same tool. OpenCode accepts only shared hooks.

Sync merges enabled hooks in name order. When the last hook goes away, sync
removes the file or settings key it managed.

| Tool | Installed form |
|---|---|
| Claude Code | Only the `hooks` key in `settings.json`, subject to the [shared file rules](sync.md#shared-files) |
| Codex, Grok | `{"hooks": ...}` |
| Cursor | `{"version": 1, "hooks": ...}` |
| Antigravity | `{"agent-config": ...}` |
| OpenCode | [opencode-hooks.js](../opencode-hooks.js) with the merged hooks inserted |

The OpenCode plugin sends Claude Code-style JSON to the hook command.
`tool_input` contains OpenCode's own arguments, such as `filePath`. A
before-hook that exits with code 2 blocks the tool and reports stderr.
