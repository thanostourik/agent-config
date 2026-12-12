import re

from .common import SKILL_DESTINATIONS, TOOLS, parse_harness
from .jira import foblet_urls


DEFAULT_KEY = r"[a-z][a-z0-9_-]*"
DEFAULT_PATH = rf"{DEFAULT_KEY}(?:\.{DEFAULT_KEY})*"
SKILL_DEFAULT = re.compile(r"\{\{defaults\.(" + DEFAULT_PATH + r")\}\}")


ALLOW_RESTRICTED = "{{allow.restricted}}"


JIRA_FOBLET = "{{jira.foblet}}"


def valid_skill_default(value):
    return all(isinstance(item, str) and bool(item.strip()) and item == item.strip()
               and len(item.splitlines()) == 1 and "{{" not in item and "}}" not in item
               for item in (value if isinstance(value, list) else [value]))


def flatten_defaults(defaults, path):
    values = {}
    for key, value in defaults.items():
        name = f"{path}.{key}"
        if not re.fullmatch(DEFAULT_KEY, key):
            raise ValueError(f"invalid default key in {name}")
        if isinstance(value, dict) and value:
            for child, item in flatten_defaults(value, name).items():
                values[f"{key}.{child}"] = item
        elif valid_skill_default(value):
            values[key] = value
        else:
            raise ValueError(f"{name} must be a nonempty object, a nonempty single-line "
                             "string without surrounding whitespace or {{ or }}, "
                             "or a list of such strings")
    return values


def render_skill_default(value):
    if isinstance(value, list):
        return ", ".join(value) or "none"
    return value


def render_marker(contents, marker, value, source):
    """Replace {{name.key}} with value; any other {{name marker stops sync."""
    name = marker[2:].partition(".")[0]
    if re.search(rf"\{{\{{\s*{name}\b", contents.replace(marker, "")):
        raise ValueError(f"{source}: malformed {name} marker; use {marker}")
    return contents.replace(marker, render_skill_default(value))


def render_allow(contents, config, source):
    restricted = config.get("allow", {}).get("restricted", [])
    return render_marker(contents, ALLOW_RESTRICTED, restricted, source)


def render_skill_markdown(skill, config):
    markdown = {file: file.read_bytes().decode("utf-8") for file in sorted(skill.rglob("*"))
                if file.is_file() and file.suffix.lower() == ".md"}
    declared = set()
    for file, contents in markdown.items():
        declared.update(SKILL_DEFAULT.findall(contents))
        if re.search(r"\{\{\s*defaults\b", SKILL_DEFAULT.sub("", contents)):
            raise ValueError(f"{file}: malformed defaults marker; "
                             "use {{defaults.name}}")
    entry = (config.get("skills") or {}).get(skill.name, {})
    values = entry.get("defaults", {})
    unknown = values.keys() - declared
    if unknown:
        raise ValueError(f"configuration skills.{skill.name}.defaults has unsupported "
                         f"options: {', '.join(sorted(unknown))}")
    missing = declared - values.keys()
    if missing:
        raise ValueError(f"configuration skills.{skill.name}.defaults is missing "
                         f"values: {', '.join(sorted(missing))}")
    urls = foblet_urls(config)
    return {file: render_marker(render_allow(
                SKILL_DEFAULT.sub(lambda match: render_skill_default(values[match[1]]),
                                  contents), config, file), JIRA_FOBLET, urls, file).encode("utf-8")
            for file, contents in markdown.items()}


def skill_harnesses(entry):
    """Read our single-line metadata.harness string, not general YAML."""
    lines = entry.read_text().splitlines()
    if not lines or lines[0] != "---":
        return list(TOOLS)
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError(f"{entry}: frontmatter must end with ---") from None
    in_metadata = False
    harnesses = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_metadata = line.rstrip() == "metadata:"
            if line.startswith("metadata:") and not in_metadata:
                raise ValueError(f"{entry}: metadata must be a block starting with metadata:")
            continue
        if not in_metadata or not line.lstrip().startswith("harness:"):
            continue
        match = re.fullmatch(r'  harness: "([a-z, -]+)"\s*', line)
        if not match:
            raise ValueError(f'{entry}: use exactly two spaces then harness: "grok, opencode"')
        if harnesses is not None:
            raise ValueError(f"{entry}: duplicate metadata.harness")
        harnesses = parse_harness(entry, match[1], list(SKILL_DESTINATIONS))
    return harnesses if harnesses is not None else list(TOOLS)
