import json

from .common import JIRA_URLS, ROOT, SKILL_DESTINATIONS, TOOLS, is_enabled
from .jira import foblet_urls, jira_servers
from .mcp import (MCP_JSON, MCP_TOML, mcp_gui_env, opencode_server, stdio_server,
                  toml_server)
from .skills import (JIRA_FOBLET, render_allow, render_defaults, render_marker,
                     render_skill_markdown, skill_harnesses)


CURSOR_HEADER = "---\ndescription: Personal agent configuration\nglobs: \nalwaysApply: true\n---\n\n"


def desired_files(config, home, hooks_by_tool):
    """Return the files the repository wants installed, and which are executable."""
    files = {}
    executable = set()
    skill_names = set()
    agent_names = set()
    agents = config.get("agents") or {}
    recorder = agents.get("verify-recorder", {})
    settings = recorder.get("defaults", {}) if recorder.get("enabled", True) else {}
    choice = ", ".join(f"{key} `{value}`" for key, value in settings.items() if value != "inherit")
    source = ROOT / "instructions/common.md"
    common = render_marker(source.read_text().strip(), "{{agents.verify-recorder}}",
                           choice or "the current session's settings", source)

    for tool, destinations in TOOLS.items():
        specific = (ROOT / f"instructions/{tool}.md").read_text().strip()
        contents = render_allow("\n\n".join(part for part in [common, specific] if part),
                                config, f"instructions for {tool}")
        if contents:
            if tool == "cursor":
                contents = CURSOR_HEADER + contents
            files[home / destinations["instructions"]] = (contents + "\n").encode()

        agents_dir = ROOT / "agents" / tool
        if agents_dir.is_dir():
            for agent in sorted(agents_dir.iterdir()):
                if not agent.is_file():
                    continue
                contents = agent.read_bytes().decode("utf-8")
                if not contents.strip():
                    continue
                agent_names.add(agent.stem)
                selection = agents.get(agent.stem, {}).get("defaults")
                if selection and selection["provider"] != tool.removesuffix("-code"):
                    continue
                rendered = render_defaults({agent: contents}, config, "agents", agent.stem)
                if is_enabled(config, "agents", agent.stem):
                    files[home / destinations["agents"] / agent.name] = rendered[agent].encode()

    for entry in sorted((ROOT / "skills").glob("*/SKILL.md")):
        skill = entry.parent
        if not entry.is_file() or not entry.read_text().strip():
            continue
        skill_names.add(skill.name)
        markdown = render_skill_markdown(skill, config)
        harnesses = skill_harnesses(entry)
        if not is_enabled(config, "skills", skill.name):
            continue
        if (JIRA_FOBLET in entry.read_text()
                and not foblet_urls(config)):
            continue
        for harness in harnesses:
            destination = home / SKILL_DESTINATIONS[harness] / skill.name
            for file in sorted(skill.rglob("*")):
                if file.is_file():
                    target = destination / file.relative_to(skill)
                    files[target] = markdown[file] if file in markdown else file.read_bytes()
                    if file.stat().st_mode & 0o111:
                        executable.add(target)

    for section, names in (("skills", skill_names), ("agents", agent_names)):
        unknown = {name for name, entry in (config.get(section) or {}).items()
                   if entry.get("defaults") and name not in names}
        if unknown:
            raise ValueError(f"configuration defaults name no populated {section} entry: "
                             f"{', '.join(sorted(unknown))}")

    for tool, hooks in hooks_by_tool.items():
        if tool == "claude-code":
            continue
        if tool == "opencode":
            plugin = (ROOT / "opencode-hooks.js").read_text()
            files[home / TOOLS[tool]["hooks"]] = plugin.replace(
                "__HOOKS__", json.dumps(hooks, indent=2)).encode()
            continue
        if tool == "cursor":
            wrapper = {"version": 1, "hooks": hooks}
        elif tool == "gemini":
            wrapper = {"agent-config": hooks}
        else:
            wrapper = {"hooks": hooks}
        files[home / TOOLS[tool]["hooks"]] = (json.dumps(wrapper, indent=2) + "\n").encode()

    for script in sorted((ROOT / "bin").glob("*")):
        if script.is_file():
            target = home / ".local/bin" / script.name
            files[target] = script.read_bytes()
            executable.add(target)
    servers = jira_servers(config)
    if servers:
        lines = [f"{url}\t{gate}" if gate else url for _name, url, gate in servers]
        files[home / JIRA_URLS] = ("\n".join(lines) + "\n").encode()
        files[home / ".config/autostart/jira-vault-unlock.desktop"] = (
            "[Desktop Entry]\nType=Application\nName=Unlock Jira vault\n"
            f"Exec={home}/.local/bin/mcp-atlassian-start --unlock\n"
            "NoDisplay=true\n").encode()
    return files, executable


def desired_entries(config, home, hooks_by_tool):
    """Return the values sync owns inside tool-owned files, as <file>#<key> -> value."""
    entries = {}
    hooks = hooks_by_tool.get("claude-code")
    if hooks is not None:
        # Claude Code keeps hooks inside settings.json next to unrelated
        # settings, so sync owns only the "hooks" key.
        entries[f"{TOOLS['claude-code']['hooks']}#hooks"] = hooks
    helper = home / ".local/bin/mcp-atlassian-start"
    env = mcp_gui_env()
    for name, url, gate in jira_servers(config):
        for relative, bucket, flavor in MCP_JSON:
            server = opencode_server if flavor == "opencode" else stdio_server
            entries[f"{relative}#{bucket}.{name}"] = server(helper, url, env, gate)
        for relative in MCP_TOML:
            entries[f"{relative}#mcp_servers.{name}"] = toml_server(helper, url, env, gate)
    return entries
