import json
import re

from .common import ROOT
from .jira import jira_servers
from .skills import valid_skill_default


ALLOW_ENTRY = re.compile(r"^[A-Za-z0-9-]+(/[A-Za-z0-9._-]+)?$")


def merge_config(defaults, overrides):
    merged = defaults.copy()
    for key, value in overrides.items():
        if isinstance(merged.get(key), dict) and isinstance(value, dict):
            value = merge_config(merged[key], value)
        merged[key] = value
    return merged


def load_config():
    data = {}
    for name in ("config.defaults.json", "config.json"):
        path = ROOT / name
        if name == "config.json" and not path.exists():
            continue
        layer = json.loads(path.read_text())
        if not isinstance(layer, dict):
            raise ValueError(f"{name} must be a JSON object")
        data = merge_config(data, layer)
    for section in ("skills", "agents", "hooks"):
        items = data.get(section)
        if items is None:
            continue
        if not isinstance(items, dict):
            raise ValueError(f"configuration {section} must be an object")
        for name, entry in items.items():
            if not isinstance(entry, dict):
                raise ValueError(f"configuration {section}.{name} must be an object")
            if "enabled" in entry and not isinstance(entry["enabled"], bool):
                raise ValueError(
                    f"configuration {section}.{name}.enabled must be true or false")
            if section == "skills" and "defaults" in entry:
                defaults = entry["defaults"]
                if not isinstance(defaults, dict):
                    raise ValueError(f"configuration skills.{name}.defaults must be an object")
                for key, value in defaults.items():
                    if not valid_skill_default(value):
                        raise ValueError(
                            f"configuration skills.{name}.defaults.{key} must be a "
                            "nonempty, single-line string without surrounding whitespace "
                            "or {{ or }}, or a list of such strings")
    allow = data.get("allow", {})
    if not isinstance(allow, dict) or allow.keys() - {"restricted"}:
        raise ValueError("configuration allow must be an object whose only key is restricted")
    restricted = allow.get("restricted", [])
    if not isinstance(restricted, list) or not all(
            isinstance(entry, str) and ALLOW_ENTRY.match(entry) for entry in restricted):
        raise ValueError("configuration allow.restricted must be a list of GitHub "
                         "owners or owner/repo names")
    mcp = data.get("mcp")
    if mcp is not None:
        if not isinstance(mcp, dict):
            raise ValueError("configuration mcp must be an object")
        for name, entry in mcp.items():
            if not isinstance(entry, dict):
                raise ValueError(f"configuration mcp.{name} must be an object")
            if "enabled" in entry and not isinstance(entry["enabled"], bool):
                raise ValueError(f"configuration mcp.{name}.enabled must be true or false")
    jira_servers(data)
    return data
