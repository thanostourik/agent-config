import re

from .common import SKILL_DESTINATIONS, TOOLS
from .jira import jira_instances


SKILL_DEFAULT = re.compile(r"\{\{defaults\.([a-z][a-z0-9_]*)\}\}")


ALLOW_RESTRICTED = "{{allow.restricted}}"


JIRA_FOBLET = "{{jira.foblet}}"


def valid_skill_default(value):
    if isinstance(value, list):
        return all(valid_skill_default_text(item) for item in value)
    return valid_skill_default_text(value)


def valid_skill_default_text(value):
    return (isinstance(value, str) and bool(value.strip()) and value == value.strip()
            and len(value.splitlines()) == 1 and "{{" not in value and "}}" not in value)


def render_skill_default(value):
    if isinstance(value, list):
        return ", ".join(value) or "none"
    return value


def render_allow(contents, config, source):
    if re.search(r"\{\{\s*allow\b", contents.replace(ALLOW_RESTRICTED, "")):
        raise ValueError(f"{source}: malformed allow marker; use {ALLOW_RESTRICTED}")
    restricted = config.get("allow", {}).get("restricted", [])
    return contents.replace(ALLOW_RESTRICTED, render_skill_default(restricted))


def render_jira_foblet(contents, config, source):
    if re.search(r"\{\{\s*jira\b", contents.replace(JIRA_FOBLET, "")):
        raise ValueError(f"{source}: malformed jira marker; use {JIRA_FOBLET}")
    urls = [url for _name, url, _gate, foblet in jira_instances(config) if foblet]
    return contents.replace(JIRA_FOBLET, render_skill_default(urls))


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
    return {file: render_jira_foblet(render_allow(
                SKILL_DEFAULT.sub(lambda match: render_skill_default(values[match[1]]),
                                  contents), config, file), config, file).encode("utf-8")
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
        harnesses = [name.strip() for name in match[1].split(",")]
        if any(name not in SKILL_DESTINATIONS for name in harnesses):
            raise ValueError(
                f"{entry}: harness names must be one of {', '.join(SKILL_DESTINATIONS)}")
        if len(set(harnesses)) != len(harnesses):
            raise ValueError(f"{entry}: duplicate harness names")
    return harnesses if harnesses is not None else list(TOOLS)
