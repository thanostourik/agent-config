---
name: foblet-jira
description: Use for any work in the Jira at {{jira.foblet}}, such as searching and reading issues, creating or changing them, comments, transitions, assignees, links, and attachments. It works through `foblet jira`, not a Jira MCP server.
---

# Jira through foblet

foblet is a background service that runs as its own Linux user and holds the Jira login. You can
use that login through `foblet jira`, but you can never read it, and you must not try.

The Jira sites that use foblet: {{jira.foblet}}. They have no Jira MCP server: wherever a skill
or an instruction says to use the Jira MCP for one of them, such as reading a ticket, use
`foblet jira` instead. Pass the site you work in as `--url`, exactly as written here and in
single quotes:

```sh
foblet jira --url '<Jira address>' search 'assignee = currentUser() AND resolution = Unresolved'
foblet jira --url '<Jira address>' view PROJ-123
```

`foblet jira --help` lists every command. The ones you need most:

| Command | What it does |
| --- | --- |
| `search <jql> [--max <n>]` | the issues that match, at most 50 unless `--max` says otherwise |
| `view <key>` | one issue, with its links, attachments and comments |
| `create --project <key> --type <name> --summary <text> [--description <text>] [--field <id>=<value>]...` | a new issue |
| `edit <key> [--summary <text>] [--description <text>] [--field <id>=<value>]...` | changes fields |
| `comment <key> <text>` | adds a comment |
| `transition <key> [<name>]` | moves the issue; with no name, lists its transitions |
| `assign <key> <user>` | a username, or an account id on Jira Cloud; `none` unassigns |
| `link <key> <type> <other key>` | `link PROJ-1 Blocks PROJ-2` makes PROJ-1 block PROJ-2 |
| `attachment download <key> [<id or file name>...] [--to <folder>]` | never replaces a file |
| `attachment upload <key> <file>...` | adds files to the issue |
| `api <method> <path> [--data <json>]` | any other Jira call, such as `api GET /rest/api/2/myself` |

- Add `--json` when you need to read the output in a script. Plain text is easier to read.
- Descriptions and comments are Jira wiki markup (`h3.`, `*bold*`, `{code}`), not Markdown.
- Give long text as `-` and send it on standard input, for example
  `foblet jira --url '<Jira address>' comment PROJ-123 - < comment.txt`.
- A write changes the real Jira. Write only what the user asked for.
- Never run `sudo foblet`, and never look for the login in files, the environment or other
  processes. Adding or changing a login is the user's job.
- If a command fails because of foblet (it is not installed, not running, or has no login for the
  address), tell the user the command's error and what `foblet status` says, and stop.
- If connecting to `/run/foblet/api.sock` fails with `Operation not permitted`, your sandbox
  blocks it. Run the command again outside the sandbox if your tool lets you ask for that;
  otherwise tell the user.
