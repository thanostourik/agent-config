import json
import os
import tomllib
from pathlib import Path

from .common import MISSING, canonical, digest
from .mcp import edit_toml
from .state import back_up, blocking_parent, decide, write_file


def edit_json(data, changes):
    for keys, value in changes.items():
        bucket = data
        for key in keys[:-1]:
            bucket = bucket.setdefault(key, {})
        if value is not MISSING:
            bucket[keys[-1]] = value
            continue
        bucket.pop(keys[-1], None)
        if not bucket and len(keys) > 1:
            del data[keys[0]]
    return json.dumps(data, indent=2) + "\n"


def read_shared(home, relative):
    """Read a tool-owned file that holds sync entries.

    A symlink is followed: the file belongs to the tool and the user, so it
    stays where they put it.
    """
    path = Path(os.path.realpath(home / relative))
    if not path.exists():
        return path, None, {}
    if not path.is_file():
        raise ValueError(f"{path} is not a file")
    raw = path.read_bytes()
    if not raw.strip():
        return path, raw, {}
    data = tomllib.loads(raw.decode()) if relative.endswith(".toml") else json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must be a JSON object")
    return path, raw, data


def entry_value(path, data, keys):
    for key in keys[:-1]:
        data = data.get(key, {})
        if not isinstance(data, dict):
            raise ValueError(f"{path}: {key} must be an object")
    return data.get(keys[-1], MISSING)


def plan_entries(home, entries, recorded):
    """Decide each entry sync owns inside a tool-owned file.

    Return the wanted hashes, the verbs, the files read as relative path ->
    (path, raw bytes, data), and the changes as relative path -> keys -> value.
    """
    shared = {}

    def entry_hash(key):
        relative, _, dotted = key.partition("#")
        if relative not in shared:
            shared[relative] = read_shared(home, relative)
        path, _raw, data = shared[relative]
        value = entry_value(path, data, dotted.split("."))
        return None if value is MISSING else digest(canonical(value).encode())

    wanted = {key: digest(canonical(value).encode()) for key, value in entries.items()}
    verbs = decide(wanted, recorded, entry_hash)
    changes = {}
    for key, verb in verbs.items():
        if verb not in ("keep", "forget"):
            relative, _, dotted = key.partition("#")
            changes.setdefault(relative, {})[tuple(dotted.split("."))] = entries.get(
                key, MISSING)
    return wanted, verbs, shared, changes


def render_entries(home, shared, changes):
    """Return the new text of each changed file, and whether a missing file's parent blocks."""
    blocked = False
    for relative in changes:
        path, raw, _data = shared[relative]
        parent = blocking_parent(home, path, set()) if raw is None else None
        if parent:
            print(f"BLOCKED (parent is not a folder): {parent}")
            blocked = True
    # Every shared file is rendered before the first write, so a file sync
    # cannot edit safely stops the run with nothing written.
    rewrites = {}
    for relative, changes_here in changes.items():
        path, raw, data = shared[relative]
        if relative.endswith(".toml"):
            rewrites[relative] = edit_toml(path, raw.decode() if raw else "", changes_here)
        else:
            rewrites[relative] = edit_json(data, changes_here)
    return rewrites, blocked


def write_entries(home, shared, rewrites, stamp):
    for relative, contents in rewrites.items():
        path, raw, _data = shared[relative]
        # The tools rewrite these files while they run. Do not write over a
        # change that arrived after sync read the file.
        if (path.read_bytes() if path.is_file() else None) != raw:
            raise ValueError(f"{path} changed during sync; run again")
        if raw is not None:
            back_up(home, relative, stamp, path)
        write_file(path, contents.encode(), stamp)
