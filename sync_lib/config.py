import json
import re

from .common import ROOT
from .jira import jira_servers
from .skills import DEFAULT_KEY, flatten_defaults


PROVIDER_VALUE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:/@+\[\]-]*")
ALLOW_ENTRY = re.compile(r"^[A-Za-z0-9-]+(/[A-Za-z0-9._-]+)?$")


def merge_config(defaults, overrides):
    merged = defaults.copy()
    if ("provider" in defaults and "provider" in overrides
            and defaults["provider"] != overrides["provider"]):
        merged.pop("model", None)
        merged.pop("effort", None)
    for key, value in overrides.items():
        if isinstance(merged.get(key), dict) and isinstance(value, dict):
            value = merge_config(merged[key], value)
        merged[key] = value
    return merged


def validate_model(settings, path):
    for key, value in settings.items():
        if not isinstance(value, str) or not PROVIDER_VALUE.fullmatch(value):
            raise ValueError(f"invalid {path}.{key}: expected a single identifier")


def validate_providers(providers, path, shared=None):
    if not isinstance(providers, dict):
        raise ValueError(f"{path} must be an object")
    fields = {"model", "effort"}
    for name, settings in providers.items():
        if not re.fullmatch(DEFAULT_KEY, name) or (shared is not None and name not in shared):
            raise ValueError(f"{path}: unknown provider {name}")
        if (not isinstance(settings, dict) or not settings or settings.keys() - fields
                or (shared is None and settings.keys() != fields)):
            raise ValueError(f"{path}.{name} must specify model and effort "
                             "(overrides may specify just one)")
        validate_model(settings, f"{path}.{name}")


def agent_defaults(defaults, providers, path):
    provider = defaults.get("provider")
    if not isinstance(provider, str) or provider not in providers:
        raise ValueError(f"{path}.provider must name a configured provider "
                         f"({', '.join(providers)})")
    if defaults.keys() - {"provider", "model", "effort"}:
        raise ValueError(f"{path} accepts only provider, model and effort")
    validate_model(defaults, path)
    return providers[provider] | defaults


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
    providers = data.get("providers", {})
    validate_providers(providers, "configuration providers")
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
            if section in ("skills", "agents") and "defaults" in entry:
                defaults = entry["defaults"]
                path = f"configuration {section}.{name}.defaults"
                if not isinstance(defaults, dict):
                    raise ValueError(f"{path} must be an object")
                if section == "agents":
                    entry["defaults"] = agent_defaults(defaults, providers, path)
                    continue
                if "providers" in defaults:
                    validate_providers(defaults["providers"], f"{path}.providers", providers)
                entry["defaults"] = flatten_defaults(defaults, path)
    review = (data.get("skills") or {}).get("peer-review", {})
    reviewers = review.get("defaults", {}).get("reviewers", [])
    if not isinstance(reviewers, list) or set(reviewers) - providers.keys():
        raise ValueError("configuration skills.peer-review.defaults.reviewers must list "
                         f"configured providers ({', '.join(providers)})")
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
