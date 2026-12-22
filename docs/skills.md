# Skills and scripts

Every skill installs to all six tools unless noted. The agent starts most of them by
itself when the task fits. Skills marked *Manual* run only when you name them:

- Claude Code, Cursor, Grok, Antigravity, OpenCode: type `/skill-name`, for example `/squash-merge-pr`.
- Codex: type `$skill-name`, for example `$squash-merge-pr`.

To turn a skill off or change its defaults, see [configuration.md](configuration.md).
To add a skill or choose which tools get it, see [Adding a skill](configuration.md#adding-a-skill).

## Pull requests

| Skill | What it does |
|---|---|
| `file-pr` | Writes the PR title and description from the final diff, including verification and any release steps. |
| [`catch-up`](../skills/catch-up/SKILL.md) | *Manual.* Recaps a thread and recommends the next step. Its [read-only helper](../skills/catch-up/catch-up) inspects worktrees, divergence and overlapping paths, rechecks refs before `modernize` pushes, and compares published trees with verified ones. Pauses for design decisions and asks before dropping obsolete work. Say "report only" to skip updates. |
| `modernize` | Rebases a branch onto its base (by default the PR's base branch) and pushes it. Also handles stacked PR branches with `gh stack`. |
| `takeover` | Takes over a colleague's PR and works on it until it is ready for you to merge. It never merges. |
| `tourik` | "Tourik mode": you are not watching, and the agent owns the work until the PR is ready. It never merges. |
| `squash-merge-pr` | *Manual.* Squash-merges all open PRs of the thread, in the right order and in every repository, or only the PRs you name. When a PR's base moved, it first rebases the PR with `modernize`, resolves conflicts, and waits for the checks. It deletes the merged branches, and once no PR of the thread is open, its worktrees too. |

## Reviews

| Skill | What it does |
|---|---|
| `peer-review` | Runs the named reviewers in parallel, or by default two that are not the main agent's own provider. Codex, Claude, Grok, Cursor Grok and Gemini report findings without editing the target. |
| `peer-review-loop` | The main agent decides which findings to fix, verifies changes and repeats peer review as needed within the round budget. A fresh reviewer checks the evidence. Follow-up loops cover new commits. |
| `depatch` | Checks whether code reads like patches piled on patches or is more complicated than it needs to be. A fresh agent designs it from scratch without seeing the code, then compares. It changes no code. It uses the [configured blind reviewer](configuration.md#models-and-effort) unless you name one, for example `depatch with claude`. |

## Planning and writing

| Skill | What it does |
|---|---|
| `grill-me` | Interviews you about a plan or decision in rounds of numbered questions, each with a recommended answer. |
| `html-communication` | Presents a plan, report, comparison, or UI mockup as one readable HTML file. |
| `draftie` | Uploads an HTML file to draftie and returns its link, or reads, updates, or deletes an existing draft from a draftie link. Needs `npx draftie auth login` once. |
| `bro` | *Manual.* Restates the last message in plain language, without jargon. |

## Coordination and tickets

| Skill | What it does |
|---|---|
| `t3-fan-out` | Starts one T3 thread and worktree per task, waits for all of them, and reports once. Use "detach" to skip waiting or "delegates" to run tasks as delegates. Both threads and delegates inherit the current thread's provider, model, and effort unless you override them. |
| `create-jira-issue` | Drafts or creates Jira issues using your connected Jira tools. Drafting writes only the title and description for review; creating asks which project to use first if you did not name one. |
| `foblet-jira` | Tells agents how to use `foblet jira` for the Jira instances that set `"foblet": true`. Sync installs it only when one does. |

## Mobile apps

| Skill | What it does |
|---|---|
| `setup-mobile-releases` | Gives an Expo app two commands that run locally, one that releases a version and one that promotes a tested preview version to production. Optional GitHub workflows run the same commands. Expo hosts the builds and over-the-air updates, without the app stores. Modes: setup, audit (changes nothing) and update. It never starts a release. |

Its `scripts/check-app-config.mjs` checks, without contacting Expo, that versions and
runtimes reach the app config and that a new version alone does not force a new build. It
needs the app's dependencies installed.

## Verification

These install to Claude Code, Codex, Grok, Cursor, and Antigravity, not to OpenCode.
[verification.md](verification.md) explains how to use them.

| Skill | What it does |
|---|---|
| `create-project-local-stack` | *Manual.* Writes `local-stack/` in a project: one command that starts everything the app needs, either for local development (`up`) or isolated for agents (`up --app --stubs --name <name>`). |
| `create-project-verification-skill` | *Manual.* Generates the project's `verify-<app>` skill. Modes: default (records every feature), `quick` (sets up the environment and one starter recipe), and `add <surface>` (adds another surface, such as a phone app, to an existing verify skill). |
| `maintain-project-verification-skill` | *Manual.* Upgrades the current project's verification skill. Use `all [folders...]` from anywhere to upgrade several projects. [Batch maintenance](verification.md#keep-up-with-this-repository) explains discovery and reporting. |
| `with-verification` | Add "with verify" or "with verification" to any request. The agent finds the project's `verify-<app>` skill (or its companion QA repository) and runs it before calling the work done. |

The generator and its `references/upgrade` script share
`references/copy-files <skill folder> <core|playwright|maestro> ...`. Run it from
the project root. `core` writes the shipped commands and instructions, the Claude
stub and recorder, and the cache ignore rule. Each driver group copies only
its executables. Project helpers, version files and recipes stay in place.

The maintenance skill's `batch-maestro <skill folder>` helper lists standalone
Maestro calls on stderr and prints a reviewable patch for adjacent literal
flows on stdout. Run it from the project root. Maintenance checks the shell
context and converts eligible sequences the patch misses.

The maintenance skill's bundled `discover [folders...]` helper lists local Git
repositories with tracked verification skills, once per origin or shared Git
directory. It prints one JSON record per repository or inaccessible folder and
makes no changes.

The `with-verification` skill's bundled `companion` helper finds local or
[companion skills](verification.md#companion-qa-repository). Its `lock`,
`verify` and `unlock` commands keep a companion run tied to the app checkout
that started it.

## Scripts

Sync installs the scripts in `bin/` to `~/.local/bin/`.

| Script | What it does |
|---|---|
| `peer-review` | Runs one local reviewer or prepares a delegated task. Prints the review directory under `.scratch/` first. See [setup](../SETUP.md#peer-review). |
| `modernize` | Does every git and `gh` step of the rebase, and stops when a conflict needs resolving. Needs `git`, a logged-in `gh`, and `jq`; stacked PRs also need the `gh stack` extension. |
| `squash-merge-pr` | Does every git and `gh` step of the squash merge. Needs `git`, a logged-in `gh`, and `jq`. |
| `usage-report` | Prints how many tokens each Codex and Claude Code session used, subagents included. Needs only Python. |
| `verify-time` | Breaks down how much time Claude Code sessions spent in `bin/verify` (starting the stack, running feature recipes, retries, and waiting in the memory queue). Needs only Python. |
| `mcp-atlassian-start` | Starts the sandboxed Jira MCP server using logins fetched through `jira-cred-agent`. |
| `jira-cred-agent` | Caches Bitwarden Jira and Authentik gate logins in memory so Bitwarden only needs to unlock once per desktop session. |
| `jira-gate-proxy` | Lets `mcp-atlassian-start --gate` reach a Jira instance sitting behind Authentik. |
| `guard-command` | Pre-command hook script that blocks irreversible system-wide destructive commands (Docker prunes, bulk Docker wipes, recursive `rm` on root/home/system directories, and raw disk writes), env dumps, and shell reads of `.env` and credential files. |
| `guard-read` | Pre-read hook script that blocks file read and search tools from opening `.env`, private key, and credential files. |

### Run a single peer review

From the checkout, pass the model and effort explicitly. The skill supplies
them from [provider settings](configuration.md#models-and-effort) when an agent calls the script.

```sh
peer-review codex --model "$model" --effort "$effort" --base origin/main
```

Use `--uncommitted`, `--commit <sha>` or `--prompt <file>` instead of
`--base <base>` for other targets. The command prints the review directory
and report. A nonzero exit means there is no finished review. Inspect
`run.log` and any partial report in that directory. Blocked reviewer actions are listed at the end
of the report. Source changes during a review invalidate its result.

Use `--delegate` for Gemini or a native Grok review in T3. Claude and Codex
use the CLI by default. To delegate either one on request, add
`--delegate --prompt <file>` or pipe the prompt to `--delegate --prompt -`.
Send the prepared `prompt.md` through the host. Save the finished report in
`<directory>/report.md`. Run `peer-review --check <directory>` when the delegate
stops. This releases the reservation even when no report arrived.

### Work phases

`work-phase` coordinates [review and verification](verification.md#review-and-verification-order) in the current checkout.
