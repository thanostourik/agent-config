import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .common import JIRA_URLS, is_enabled


INSTANCE_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")


FOBLET_HOST = re.compile(
    r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*"
    r"(?::([1-9][0-9]{0,4}))?")


FOBLET_MODULES = Path("/etc/foblet/modules")


FOBLET_MODULE_MARK = b"# Written by agent-config's sync, which adds and removes this module.\n"


def jira_instances(config):
    """Return (instance key, url, gate, foblet) tuples."""
    if not is_enabled(config, "mcp", "jira"):
        return []
    instances = (config.get("mcp") or {}).get("jira", {}).get("instances")
    if instances is None:
        return []
    if not isinstance(instances, dict):
        raise ValueError("config.json mcp.jira.instances must be an object")
    items = []
    for name, entry in instances.items():
        if not INSTANCE_NAME.fullmatch(name):
            raise ValueError(
                f"config.json mcp.jira.instances key {name!r} must start with a "
                "letter and use only letters, digits, _ or -")
        if not isinstance(entry, dict):
            raise ValueError(f"config.json mcp.jira.instances.{name} must be an object")
        url = entry.get("url")
        if not isinstance(url, str) or not url.strip():
            raise ValueError(
                f"config.json mcp.jira.instances.{name}.url must be a non-empty string")
        gate = entry.get("gate", False)
        if gate is not False and not valid_gate_name(gate):
            raise ValueError(
                f"config.json mcp.jira.instances.{name}.gate must be false or the name of "
                "the gate login item, on one line and without \"://\"")
        foblet = entry.get("foblet", False)
        if not isinstance(foblet, bool):
            raise ValueError(
                f"config.json mcp.jira.instances.{name}.foblet must be true or false")
        if foblet and not valid_foblet_url(url.strip()):
            raise ValueError(
                f"config.json mcp.jira.instances.{name}.url must look like https://host "
                "or https://host/path to use foblet")
        items.append((name, url.strip(), gate, foblet))
    return items


def valid_gate_name(gate):
    return (isinstance(gate, str) and gate.strip() == gate and gate != ""
            and "://" not in gate and gate.isprintable())


def valid_foblet_url(url):
    address = urlsplit(url)
    host = FOBLET_HOST.fullmatch(address.netloc)
    return (address.scheme == "https" and host is not None and int(host[1] or 1) <= 65535
            and url.isascii() and not any(c <= " " or c in "?#'\x7f" for c in url)
            and not re.search(r"%(?![0-9A-Fa-f]{2})", url)
            and not {".", ".."} & {segment.split(";")[0]
                                   for segment in re.split(r"[/\\]", unquote(address.path))})


def foblet_host(url):
    return urlsplit(url).netloc.lower().removesuffix(":443")


def foblet_urls(config):
    return [url for _name, url, _gate, foblet in jira_instances(config) if foblet]


def jira_servers(config):
    """Return (mcp name, url, gate) triples. One instance is installed as server jira."""
    items = [(name, url, gate) for name, url, gate, foblet in jira_instances(config)
             if not foblet]
    if len(items) == 1:
        return [("jira", items[0][1], items[0][2])]
    return items


def foblet_modules(config):
    """Return module name -> file contents for each foblet instance behind the gate."""
    instances = [(name, url, gate) for name, url, gate, foblet in jira_instances(config)
                 if foblet]
    hosts = [foblet_host(url) for _name, url, _gate in instances]
    modules = {}
    for name, url, gate in instances:
        if not gate:
            continue
        host = foblet_host(url)
        if hosts.count(host) > 1:
            raise ValueError(f"config.json mcp.jira.instances: {name} has \"gate\": true, "
                             f"and foblet would send its front login to every foblet "
                             f"instance on {host}: keep one foblet instance per gated host")
        module = f"{name.lower()}-gate"
        if module in modules:
            raise ValueError(f"config.json mcp.jira.instances: two instance keys make the "
                             f"foblet module name {module!r}")
        if urlsplit(url).hostname.endswith(".atlassian.net"):
            raise ValueError(f"config.json mcp.jira.instances.{name}: Jira Cloud takes its "
                             "API token in the Authorization header, which a gate takes too: "
                             "remove \"gate\"")
        modules[module] = FOBLET_MODULE_MARK + (f"[front]\nhosts = [{json.dumps(host)}]\n"
                           f"login = {json.dumps(gate)}\n"
                           'type = "basic"\n').encode()
    return modules


def check_foblet_jira():
    try:
        listed = subprocess.run(["foblet", "module", "list"], capture_output=True, text=True)
    except FileNotFoundError:
        listed = None
    if not listed or listed.returncode or not re.search(r"^jira\s", listed.stdout, re.M):
        raise ValueError('a Jira instance with "foblet": true needs foblet v0.1.0-rc.2 or '
                         'newer, which has "foblet jira"; this machine has none')


def foblet_module_changes(modules):
    """Return module name -> contents to install, or None to remove a module sync wrote."""
    installed = {}
    if FOBLET_MODULES.is_dir():
        for path in FOBLET_MODULES.glob("*.toml"):
            if not path.is_file():
                continue
            contents = path.read_bytes()
            if contents.startswith(FOBLET_MODULE_MARK):
                installed[path.stem] = contents
            elif path.stem in modules:
                raise ValueError(f"{path} was not written by sync: rename the Jira instance, "
                                 "or remove that module with sudo foblet module rm")
    changes = {name: contents for name, contents in modules.items()
               if installed.get(name) != contents}
    changes.update(dict.fromkeys(installed.keys() - modules.keys()))
    return changes


def bitwarden_logins_to_drop(home, config):
    """Whether a Jira login that moved to foblet may still sit in Bitwarden's cache."""
    path = home / JIRA_URLS
    lines = path.read_text().splitlines() if path.is_file() else []
    cached = {line.split("\t")[0].rstrip("/") for line in lines}
    return any(url.rstrip("/") in cached for url in foblet_urls(config))


def removals_first(changes):
    # A changed module is removed too: foblet refuses an add while any module holds its host.
    steps = [(name, None) for name in sorted(changes)
             if changes[name] is None or (FOBLET_MODULES / f"{name}.toml").is_file()]
    return steps + [(name, contents) for name, contents in sorted(changes.items()) if contents]


def apply_foblet_modules(changes):
    sudo = ["sudo", "-A"] if os.environ.get("SUDO_ASKPASS") else ["sudo"]
    for name, contents in removals_first(changes):
        if contents is None:
            command = [*sudo, "foblet", "module", "rm", name]
        else:
            # The file goes through a folder only root can write, so no program of
            # this user can change it between writing and foblet reading it. foblet
            # writes the module before it reloads, so a failed add is removed again,
            # or the next run would find the file in place and skip it.
            command = [*sudo, "sh", "-c", 'd=$(mktemp -d) && cat > "$d/$1.toml" && '
                       'foblet module add "$d/$1.toml" || { s=$?; foblet module rm "$1" '
                       '2>/dev/null; }; rm -rf "$d"; exit ${s:-0}', "sh", name]
        if subprocess.run(command, input=contents).returncode:
            raise ValueError(f"could not {'remove' if contents is None else 'install'} the "
                             f"foblet module {name} (see the message above), and no file was "
                             "changed. If sudo refused, run ./sync --apply in a terminal on the "
                             "machine itself, not inside a sandboxed session, or with "
                             "SUDO_ASKPASS set")
