import json
import sys

from .common import ROOT, SHARED, TOOLS, is_enabled


# Neutral event name -> per tool (native event name, matcher). A shared hook is
# {"event": ..., "command": ..., "timeout": seconds, "harness": "a, b"}.
HOOK_EVENTS = {
    "after-edit": {
        "claude-code": ("PostToolUse", "Write|Edit|MultiEdit"),
        "codex": ("PostToolUse", None),
        "grok": ("PostToolUse", "Write|Edit|MultiEdit"),
        "opencode": ("tool.execute.after", "edit|write"),
        "cursor": ("afterFileEdit", None),
        "gemini": ("PostToolUse", "edit_file|write_file"),
    },
    "before-command": {
        "claude-code": ("PreToolUse", "Bash"),
        "codex": ("PreToolUse", "Bash"),
        "grok": ("PreToolUse", "Bash"),
        "opencode": ("tool.execute.before", "bash"),
        "cursor": ("beforeShellExecution", None),
        "gemini": ("PreToolUse", "run_command"),
    },
    "before-read": {
        "claude-code": ("PreToolUse", "Read|Grep|Glob"),
        "codex": ("PreToolUse", "Read|Grep|Glob"),
        "grok": ("PreToolUse", "Read|Grep|Glob"),
        "opencode": ("tool.execute.before", "read|grep|glob"),
        "cursor": ("beforeReadFile", None),
        "gemini": ("PreToolUse", "read_file|grep_search|find_by_name"),
    },
}


def hook_harnesses(path, data):
    """Read the optional "harness" list of a shared hook, like a skill's metadata."""
    with_hooks = [name for name, destinations in TOOLS.items() if "hooks" in destinations]
    harness = data.get("harness")
    if harness is None:
        return with_hooks
    if not isinstance(harness, str):
        raise ValueError(f'{path}: harness must be a string like "claude-code, cursor"')
    harnesses = [name.strip() for name in harness.split(",")]
    if any(name not in with_hooks for name in harnesses):
        raise ValueError(f"{path}: harness names must be one of {', '.join(with_hooks)}")
    if len(set(harnesses)) != len(harnesses):
        raise ValueError(f"{path}: duplicate harness names")
    return harnesses


def native_hook(path, data, tool):
    """Translate a shared hook into one tool's event -> items object."""
    unknown = set(data) - {"event", "command", "timeout", "harness"}
    if unknown:
        raise ValueError(f"{path}: unknown keys {', '.join(sorted(unknown))}; "
                         "use event, command, timeout, harness")
    event = data.get("event")
    if not isinstance(event, str) or event not in HOOK_EVENTS:
        raise ValueError(f"{path}: event must be one of {', '.join(HOOK_EVENTS)}")
    command = data.get("command")
    if not isinstance(command, str) or not command.strip():
        raise ValueError(f"{path}: command must be a non-empty string")
    timeout = data.get("timeout")
    if timeout is not None and (isinstance(timeout, bool) or not isinstance(timeout, int)):
        raise ValueError(f"{path}: timeout must be a whole number of seconds")
    name, matcher = HOOK_EVENTS[event][tool]
    item = {"command": command}
    if timeout is not None:
        item["timeout"] = timeout
    if tool == "cursor":
        return {name: [item]}
    if tool == "opencode":
        return {name: [{"matcher": matcher, **item}]}
    item = {"type": "command", **item}
    group = {"hooks": [item]}
    if matcher:
        group = {"matcher": matcher, **group}
    return {name: [group]}


def read_hook(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise ValueError(f"{path} must be a JSON object")
    return data


def tool_hooks(config):
    """Return tool -> merged event -> items object for the enabled hooks of each tool."""
    sources = {}
    hooks_dir = ROOT / "hooks"
    for tool in (*TOOLS, SHARED):
        folder = hooks_dir / tool
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            data = read_hook(path)
            if tool == SHARED:
                for harness in hook_harnesses(path, data):
                    sources.setdefault((harness, path.stem), []).append(
                        (path, native_hook(path, data, harness)))
                continue
            if "hooks" not in TOOLS[tool]:
                raise ValueError(f"{path}: {tool} does not support hooks")
            if tool == "opencode":
                raise ValueError(f"{path}: OpenCode hooks are plugin code; "
                                 "write the hook in hooks/shared/ instead")
            for event, items in data.items():
                if not isinstance(items, list):
                    raise ValueError(f"{path}: {event} must be a list of hook items")
            sources.setdefault((tool, path.stem), []).append((path, data))
    names = {name for _, name in sources}
    unknown = set(config.get("hooks") or {}) - names
    legacy = unknown & {tool for tool in TOOLS if "hooks" in TOOLS[tool]}
    if legacy:
        raise ValueError(
            f"config.json hooks still switches whole tools: {', '.join(sorted(legacy))}. "
            "Hooks are now switched by name. Replace each tool key with the hook names "
            "you want off, or keep a hook away from one tool with its \"harness\" field.")
    if unknown:
        # A stale entry must not block the run: its hook may just have been
        # removed from the repository and its installed copies need cleanup.
        print(f"WARNING: config.json hooks names no hook file: {', '.join(sorted(unknown))}. "
              f"Known hooks: {', '.join(sorted(names)) or 'none'}", file=sys.stderr)
    merged = {}
    for (tool, name), candidates in sorted(sources.items()):
        if len(candidates) > 1:
            paths = " and ".join(str(path) for path, _ in candidates)
            raise ValueError(f"Duplicate hook {name} for {tool}: {paths}")
        if not is_enabled(config, "hooks", name):
            continue
        (_, hooks), = candidates
        for event, items in hooks.items():
            merged.setdefault(tool, {}).setdefault(event, []).extend(items)
    return merged
