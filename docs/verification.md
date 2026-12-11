# Verification

The verification skills let an agent run the real app and prove that its change works
before calling the work done. They install to Claude Code, Codex, Grok, Cursor, and
Antigravity, not to OpenCode.

## Set up a project

Both setup skills are manual. Run them from the project's root, each in a new session.

| Skill | What it writes |
|---|---|
| `create-project-local-stack` | `local-stack/`: one command that starts everything the app needs. Each copy is isolated from the others, and shared services are replaced by local stubs. Developers run it next to their IDE; agents run many isolated copies at once to test their work. |
| `create-project-verification-skill` | The project's own `verify-<app>` skill: one bash recipe per feature, the runner `bin/verify`, and a section in the project's `AGENTS.md`. When `local-stack/` exists, the skill starts the app through it. |

### Setup modes

`create-project-verification-skill` has three modes:

- `/create-project-verification-skill` (default): sets up the isolated environment and
  records a recipe for every feature in the app.
- `/create-project-verification-skill quick`: sets up the environment and one starter
  recipe so you can begin right away. Other recipes are added as future changes touch
  uncovered features, or all at once later with `/verify-<app> full`.
- `/create-project-verification-skill add <surface>`: adds a new surface (such as a phone
  app alongside a web app) to an existing `verify-<app>` skill, keeping everything in one
  skill.

If the project already has a verification skill and you are not using `add`, the generator
stops and asks whether to replace it, upgrade it, or add a surface.

## Use it every day

After setup, the project has its own `verify-<app>` skill. Agents run it automatically
before calling work done, or you can invoke it directly.

### Verification modes

- `/verify-<app>` (default): checks the current change. For a bug, the agent first runs
  the single affected feature to watch it fail, loops on that feature alone while coding,
  and runs `bin/verify affected` once at the end.
- `/verify-<app> full`: runs every feature against the production build, repairs failing
  recipes, and records new recipes for any screens, routes, actions, or expected behaviors
  that are not covered yet.

### Runner commands

The skill drives the app through `bin/verify`:

| Command | What it does |
|---|---|
| `bin/verify up [--lanes N]` / `down` | Starts (or reuses) and tears down the isolated environment. Uses the dev server by default, or the production build when `VERIFY_APP=build` is set. A second `up` restarts the app, unless its dev server reloads every changed file (the folders the skill's `reloads` file lists). `--lanes N` adds extra copies for features that must run alone. |
| `bin/verify <feature>...` | Runs one or more feature recipes by name. |
| `bin/verify affected [--dry] [--base <ref>]` | Runs recipes edited by the branch plus up to five recipes that directly test the changed functions (skipping any that already passed on the exact same code). Lists recipes one call away so the agent can run any whose behavior changed, ignores features farther away, and fails if the change adds uncovered screens, routes, or actions. |
| `bin/verify all [--failed]` | Runs every feature against the production build. `--failed` re-runs only features that failed last time, plus any whose recipe or tested code changed since. |
| `bin/verify uncovered [area]` | Lists entry points, actions, and expected behaviors that no recipe covers yet, along with every item marked "not driven" and its reason. |
| `bin/verify list` / `lint [feature...]` | Lists all feature recipes, or validates recipe rules and checks that their code citations still exist. |

All runs on the machine share a single queue. The queue keeps 20% of memory free (both on
the host and inside any container or cgroup memory limit, such as a TourikOS world) and
prioritizes smaller runs over larger ones.

In any repository, you can add "with verify" (or "with verification") to a request. The
`with-verification` skill then finds the project's `verify-<app>` skill—or its companion
QA repository—and runs it before the agent calls the work done.

## Keep up with this repository

When the generator here changes, run `./sync --apply`, then run
`/maintain-project-verification-skill` in each project. A script copies the updated
shipped files into the project and converts old recipes; the agent only handles the
project-specific items the script lists. Upgrading does not record uncovered features—run
`/verify-<app> full` when you want to fill coverage gaps.

## Companion QA repository

Some app repositories must not contain agent files, such as a client's repository.
Verification still works there through a companion QA repository: a separate repository
next to the app checkout that holds the verification skill and its recipes.

1. Create a Git repository beside the app checkout, for example `my-app-qa/` beside
   `my-app/`.
2. Open an agent session in `my-app-qa/` and run `/create-project-verification-skill`.
   Name the app repos when it asks.
3. The generator writes the verification skill and `.agents/skills/verify-<app>/apps`.
   That file maps each app name to its Git remote path (for example
   `my-app client-org/my-app`), rather than a local directory path. `bin/verify` finds the
   sibling clone by matching that remote, so keep both repositories in the same parent
   folder. All agent files stay in the QA repository.
4. In the app repository, add "with verify" to a coding request. The `with-verification`
   skill finds the companion and verifies the checkout you are changing. This works in
   worktrees too. If the app repository has its own `verify-<app>` skill, that one is
   used instead.
5. After the generator here changes, run `/maintain-project-verification-skill` from the
   QA repository.

To also keep attribution off the client's PRs, see
[Hide agent work from clients](configuration.md#hide-agent-work-from-clients).
