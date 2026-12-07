import json
import shutil
from pathlib import PurePosixPath

from .common import BACKUPS, BLOCKED, SKILL_DESTINATIONS, STATE, digest


def load_state(home):
    """Read what earlier runs installed: item -> hash of what sync wrote."""
    path = home / STATE
    if not path.exists():
        return {"files": {}, "entries": {}}
    state = json.loads(path.read_text())
    if not isinstance(state, dict) or set(state) != {"files", "entries"}:
        raise ValueError(f"{path} must hold exactly files and entries")
    for section in state.values():
        if not isinstance(section, dict) or not all(
                isinstance(value, str) for value in section.values()):
            raise ValueError(f"{path} sections must map items to hashes")
    for name, section in state.items():
        for key in section:
            relative = PurePosixPath(key.partition("#")[0] if name == "entries" else key)
            if relative.is_absolute() or ".." in relative.parts or not relative.parts:
                raise ValueError(f"{path}: {key!r} is not a path inside the home folder")
    if not all(key.partition("#")[2] for key in state["entries"]):
        raise ValueError(f"{path} entries must be named <file>#<key>")
    return state


def file_hash(target):
    """None when missing, BLOCKED for a directory. A symlink never matches a hash."""
    if target.is_symlink():
        return "symlink"
    if target.is_file():
        return digest(target.read_bytes())
    return BLOCKED if target.exists() else None


def decide(wanted, recorded, probe):
    """Apply the ownership rule to every wanted or recorded item.

    An item is clean when it equals what sync wants or what sync recorded.
    Sync changes clean items freely; anything else needs a backup. Items that
    are neither wanted nor recorded are never looked at.
    """
    verbs = {}
    for key in sorted(wanted.keys() | recorded.keys()):
        found = probe(key)
        if found is BLOCKED:
            verbs[key] = "blocked"
        elif key in wanted:
            if found is None:
                verbs[key] = "create"
            elif found == wanted[key]:
                verbs[key] = "keep"
            else:
                verbs[key] = "replace" if found == recorded.get(key) else "replace+backup"
        elif found is None:
            verbs[key] = "forget"
        else:
            verbs[key] = "delete" if found == recorded[key] else "delete+backup"
    return verbs


def announce(home, verbs, replace_existing, parents):
    """Print what happens to each item. Return True when something blocks the run."""
    blocked = False
    for key, verb in verbs.items():
        if verb == "blocked":
            print(f"BLOCKED (destination is not a file): {home / key}")
        elif key in parents:
            print(f"BLOCKED (parent is not a folder): {parents[key]}")
        elif verb.endswith("+backup") and not replace_existing:
            print(f"BLOCKED (requires --replace-existing): {home / key}")
        else:
            if verb not in ("keep", "forget"):
                print(f"{verb.replace('+', ' + ').upper()}: {home / key}")
            continue
        blocked = True
    return blocked


def blocking_parent(home, target, removed):
    for parent in target.parents:
        if parent == home:
            return None
        if (parent.is_symlink() or parent.exists()) and not parent.is_dir():
            return None if parent in removed else parent
    return None


def back_up(home, relative, stamp, source=None):
    backup = home / BACKUPS / stamp / relative
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source or home / relative, backup, follow_symlinks=False)
    print(f"BACKUP: {backup}")


def write_file(target, contents, stamp, executable=False):
    target.parent.mkdir(parents=True, exist_ok=True)
    # Replace the directory entry, never write through an existing symlink.
    temporary = target.with_name(f".{target.name}.sync-{stamp}")
    try:
        with temporary.open("xb") as stream:
            stream.write(contents)
        if executable:
            temporary.chmod(0o755)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def prune(home, target):
    """Remove the emptied folders of a skill, never the skills folder itself."""
    for relative in SKILL_DESTINATIONS.values():
        root = home / relative
        if root not in target.parents:
            continue
        for folder in target.parents:
            if folder == root or folder.is_symlink():
                return
            try:
                folder.rmdir()
            except FileNotFoundError:
                continue
            except OSError:
                return


def plan_files(home, files, executable, recorded):
    """Return the wanted hash and the verb of every wanted or recorded file."""
    wanted = {target.relative_to(home).as_posix(): digest(contents)
              for target, contents in files.items()}
    verbs = decide(wanted, recorded, lambda key: file_hash(home / key))
    for key, verb in verbs.items():
        if (verb == "keep" and home / key in executable
                and not (home / key).stat().st_mode & 0o111):
            verbs[key] = "chmod"
    return wanted, verbs


def apply_files(home, verbs, files, executable, stamp):
    # Deletions come first so a file that became a folder of the same name works.
    for key, verb in verbs.items():
        target = home / key
        if verb.startswith("delete"):
            if verb == "delete+backup":
                back_up(home, key, stamp)
            target.unlink()
        if verb.startswith("delete") or verb == "forget":
            prune(home, target)
    for key, verb in verbs.items():
        target = home / key
        if verb == "chmod":
            target.chmod(0o755)
        elif verb in ("create", "replace", "replace+backup"):
            if verb == "replace+backup":
                back_up(home, key, stamp)
            write_file(target, files[target], stamp, target in executable)
