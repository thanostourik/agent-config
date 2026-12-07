import json
import os
import tomllib
from pathlib import Path

from .common import MISSING, canonical


MCP_JSON = (
    (".cursor/mcp.json", "mcpServers", "stdio"),
    (".claude.json", "mcpServers", "stdio"),
    (".config/opencode/opencode.json", "mcp", "opencode"),
    (".gemini/config/mcp_config.json", "mcpServers", "stdio"),
)


MCP_TOML = (".codex/config.toml", ".grok/config.toml")


def mcp_gui_env():
    runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    return {
        "DISPLAY": os.environ.get("DISPLAY") or ":0",
        "DBUS_SESSION_BUS_ADDRESS": (
            os.environ.get("DBUS_SESSION_BUS_ADDRESS") or f"unix:path={runtime}/bus"),
        "XDG_RUNTIME_DIR": runtime,
    }


def server_args(url, gate):
    return [url, "--gate"] if gate else [url]


def stdio_server(helper, url, env, gate):
    return {"command": str(helper), "args": server_args(url, gate), "env": env}


def opencode_server(helper, url, env, gate):
    return {
        "type": "local",
        "command": [str(helper), *server_args(url, gate)],
        "enabled": True,
        "environment": env,
        "timeout": 180000,
    }


def toml_scalar(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_scalar(item) for item in value) + "]"
    if not isinstance(value, str):
        raise ValueError(f"unsupported TOML value {value!r}")
    return json.dumps(value)


def toml_server(helper, url, env, gate):
    return {"command": str(helper), "args": server_args(url, gate),
            "startup_timeout_sec": 180, "enabled": True, "env": env}


def render_toml_table(header, value):
    lines = [f"[{header}]"]
    lines += [f"{key} = {toml_scalar(item)}" for key, item in value.items()
              if not isinstance(item, dict)]
    text = "\n".join(lines) + "\n"
    for key, item in value.items():
        if isinstance(item, dict):
            text += "\n" + render_toml_table(f"{header}.{key}", item)
    return text


def toml_header(line):
    """Return the name parts of a [table] or [[table]] line, or None for other lines.

    tomllib reads the line, so quoted names, spaces, and trailing comments work.
    """
    if not line.lstrip().startswith("["):
        return None
    try:
        data = tomllib.loads(line)
    except tomllib.TOMLDecodeError:
        return None
    parts = []
    while isinstance(data, dict) and len(data) == 1:
        (key, data), = data.items()
        parts.append(key)
        if isinstance(data, list):
            data = data[0]
    return parts


def edit_toml(path, text, changes):
    """Replace or remove sync's [mcp_servers.<name>] tables by editing lines.

    The standard library cannot write TOML. So the result is parsed and must
    equal the original values with only these tables changed; otherwise nothing
    is written.
    """
    kept, table = [], None

    def close_table():
        # A removed table ends at its last key: the blank lines and comments
        # below it belong to whatever follows.
        end = len(table)
        while end and (not table[end - 1].strip() or table[end - 1].lstrip().startswith("#")):
            end -= 1
        kept.extend(table[end:])

    for line in text.splitlines(True):
        header = toml_header(line)
        if header is not None:
            if table is not None:
                close_table()
            table = [] if tuple(header[:2]) in changes else None
        (kept if table is None else table).append(line)
    if table is not None:
        close_table()
    rest = "".join(kept).strip()
    chunks = [rest + "\n"] if rest else []
    for keys, value in changes.items():
        if value is not MISSING:
            chunks.append(render_toml_table(".".join(keys), value))
    result = "\n".join(chunks)

    expected = tomllib.loads(text)
    for (bucket, name), value in changes.items():
        if value is MISSING:
            expected.get(bucket, {}).pop(name, None)
        else:
            expected.setdefault(bucket, {})[name] = value
    try:
        actual = tomllib.loads(result)
    except tomllib.TOMLDecodeError:
        actual = None
    for data in (expected, actual or {}):
        if data.get("mcp_servers") == {}:
            del data["mcp_servers"]
    if actual is None or canonical(actual) != canonical(expected):
        names = ", ".join(".".join(keys) for keys in changes)
        raise ValueError(f"{path}: cannot safely edit {names}. Write each one as its own "
                         "[mcp_servers.<name>] table, or remove it by hand, then run again.")
    return result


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
