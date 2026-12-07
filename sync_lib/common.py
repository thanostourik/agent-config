import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


# Per-tool destinations relative to the home directory. Source layout:
#   instructions/<tool>.md  -> instructions (common.md is prepended)
#   skills/<name>/          -> every tool unless harness says otherwise
#   agents/<tool>/<name>.*  -> agent definitions
#   hooks/<tool>/<name>.json -> one hook in the tool's native shape: event -> items
#   hooks/shared/<name>.json -> one hook in the neutral shape below, for every
#                               tool with hooks unless "harness" says otherwise
# Enabled hooks are merged per tool into one file, or for Claude Code into
# the "hooks" key of settings.json. OpenCode runs hooks only from plugins, so
# it gets opencode-hooks.js with the merged hooks filled in.
# bin/ installs to ~/.local/bin; hooks and skills call those scripts by name.
# With a Jira instance that uses Bitwarden, a login autostart entry unlocks the vault.
# A Jira instance with "foblet": true and "gate": true gets a foblet module,
# which sync installs and removes with sudo, only when it runs for the real home.
TOOLS = {
    "claude-code": {"instructions": ".claude/CLAUDE.md", "hooks": ".claude/settings.json",
                    "skills": ".claude/skills", "agents": ".claude/agents"},
    "codex": {"instructions": ".codex/AGENTS.md", "hooks": ".codex/hooks.json",
              "skills": ".codex/skills", "agents": ".codex/agents"},
    "grok": {"instructions": ".grok/AGENTS.md", "hooks": ".grok/hooks/agent-config.json",
             "skills": ".grok/skills", "agents": ".grok/agents"},
    "opencode": {"instructions": ".config/opencode/AGENTS.md",
                 "hooks": ".config/opencode/plugin/agent-config-hooks.js",
                 "skills": ".config/opencode/skill", "agents": ".config/opencode/agent"},
    "cursor": {"instructions": ".cursor/rules/agent-config.mdc", "hooks": ".cursor/hooks.json",
               "skills": ".cursor/skills", "agents": ".cursor/agents"},
    "gemini": {"instructions": ".gemini/config/AGENTS.md",
               "hooks": ".gemini/config/hooks.json",
               "skills": ".gemini/config/skills", "agents": ".gemini/config/agents"},
}


# Skill harness names. ~/.agents/skills gets only skills whose harness names "agents".
SKILL_DESTINATIONS = {**{tool: paths["skills"] for tool, paths in TOOLS.items()},
                      "agents": ".agents/skills"}


# Source folder for skills and hooks that go to every tool. It is not a destination.
SHARED = "shared"


JIRA_URLS = ".config/agent-config/jira-urls"


STATE = ".config/agent-config/state.json"


BACKUPS = ".config/agent-config/backups"


BLOCKED = object()


MISSING = object()


def is_enabled(config, section, name):
    """Missing section or name is on. load_config has checked the types."""
    return (config.get(section) or {}).get(name, {}).get("enabled", True)


def parse_harness(source, text, allowed):
    harnesses = [name.strip() for name in text.split(",")]
    if any(name not in allowed for name in harnesses):
        raise ValueError(f"{source}: harness names must be one of {', '.join(allowed)}")
    if len(set(harnesses)) != len(harnesses):
        raise ValueError(f"{source}: duplicate harness names")
    return harnesses


def canonical(value):
    """One text form for hashing and comparing entry values, never Python ==."""
    return json.dumps(value, sort_keys=True, default=str)


def digest(data):
    return hashlib.sha256(data).hexdigest()
