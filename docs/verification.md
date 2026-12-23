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

### Review and verification order

For a new task, run `bin/verify begin` on the working branch before editing.
The first run selects from all commits and local edits since that point.
It needs no previous pass and gives no credit for earlier changes. Coverage
gaps and not-driven lines still use the whole branch. Skip `begin` when
checking existing work. Use `--base <ref>` to override the comparison.

The outer workflow owns one final `verify affected` after review and
simplification. Use `--dry` to see reasons, previous timings and reuse.
Repeat `--include <feature>` to add choices to this run. Resolve new or
uncertain coverage gaps first. An unchanged inherited gap is informational.
The runner compares source, helper, recipe and runtime inputs with the saved
pass and checks the evidence files before reuse.

If a commit cleared one known failure and changed only its recipe and one
source file, replacing lines from that fix selects the surviving step's
recipe. This uses Git history even when the verification cache is empty.
For settings that cause a failure, cite the key in the step's `# expects:`
line and list the file in `# touches:`.

On a single checkout, `affected` also checks what changed since each recipe
passed. If Git has that exact input snapshot and the later changes do not
select the recipe, it stays in the branch report as checked earlier with
no fresh proof. Unlisted inputs and changed helpers keep the full selection.
Use `--base` to disable this comparison or `--include` to keep a particular
recipe on changed inputs. Unexpected failures and timeouts are retried
even when the source change would have missed them.

For slow recipes that share setup, the generator can group independent steps
with [`verify_scenario`](../skills/create-project-verification-skill/references/verify-skill.md#independent-scenarios).
On the first run, `affected` uses each group's existing `# expects:` citations
and edits to the recipe itself. Groups citing the same changed file run
together even when they name different functions. The runner reports skipped
groups and never saves a partial run as a full pass. Recipes without groups
still run in full when selected. Use `--include <feature>` to keep all its groups.

The installed `work-phase` command and the generated copy share the app
worktree's ignored task record. See [the review loop](../skills/peer-review-loop/SKILL.md)
for transitions and recovery. Supported edit hooks block writes during
checks and review. Tools outside those hooks can still write files.
The commands reject results when they detect source changes at completion.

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
| `bin/verify begin` | Records a clean starting commit per checkout until `down`. Missing or invalid starts fall back to the branch diff. |
| `bin/verify up [--lanes N]` / `down` | Starts (or reuses) and tears down the isolated environment. Uses the dev server by default, or the production build when `VERIFY_APP=build` is set. A second `up` restarts the app, unless its dev server reloads every changed file (the folders the skill's `reloads` file lists). `--lanes N` adds extra copies for features that must run alone. |
| `bin/verify <feature>...` | Runs one or more feature recipes by name. |
| `bin/verify <feature> --scenario <name>` | Runs one independent group with the common steps and cleanup. |
| `bin/verify affected [--dry] [--base <ref>] [--include <feature>]` | Selects recipes from both sides of the diff and uses changed expectations and identifiers in cited steps to distinguish checks of shared code. Skips validated reference corrections, repeated setup and Maestro navigation covered by other selected checks. The dry run explains omissions. Explicit additions always count. Warns about cleared failures without a citation of the fix, reuses passes with matching inputs and evidence, and fails on newly uncovered screens, routes or actions. |
| `bin/verify all [--failed]` | Runs every feature against the production build. `--failed` re-runs only features that failed last time, plus any whose recipe or tested code changed since. |
| `bin/verify --profile` | Ranks each feature’s latest measurement by active time. Each drive prints its five slowest features and saves a table under `.cache/profiles/`. |
| `bin/verify uncovered [area]` | Lists entry points, actions, and expected behaviors that no recipe covers yet, along with every item marked "not driven" and its reason. |
| `bin/verify list` / `lint [feature...]` | Lists all feature recipes, or validates recipe rules and checks that their code citations still exist. |

Use the slowest step and browser call counts to find redundant work. Browser duration
is part of active time. Queue waits are separate. Compare the same passing recipes
under similar load. Timing reports omit command arguments and step text. Performance
hints from `verify lint` are advisory.

On Linux, upgraded runners sharing a runtime directory coordinate through file locks,
even across PID namespaces. Each drive keeps its own limit from `--jobs`, the project's
`jobs` file or the machine's core count, in that order. The shared queue gives drives
of up to five features priority over larger drives. It reserves 20% of host and cgroup
memory by default and always lets one feature start.

When Linux reports CPU pressure, the queue also adjusts how many features can start
across all drives. On 32 logical CPUs the limit starts at 24 and can fall to 12.
Running features continue. Without pressure data the memory checks still apply.
See the [generated skill](../skills/create-project-verification-skill/references/verify-skill.md)
for the thresholds and wait breakdown. Upgrade projects sharing the queue together.
Older runners can bypass the CPU limit and PID-based runners miss the reservations.

In any repository, you can add "with verify" (or "with verification") to a request. The
`with-verification` skill then finds the project's `verify-<app>` skill—or its companion
QA repository—and runs it before the agent calls the work done.

## Keep up with this repository

After updating the generator, run `./sync --apply` to install the new skills.
Developers running a project's committed verification skill need only the project
and its dependencies.

- Run `/maintain-project-verification-skill` in a project to upgrade it.
- Run `/maintain-project-verification-skill all` from anywhere for the host's local
  projects. Without a project list it searches below the current folder.
  Supply folders to limit the search, for example
  `/maintain-project-verification-skill all ./apps ./services`.

Batch mode groups worktrees, duplicate clones and skills in the same repository.
It skips upgrades already underway and continues past blocked projects. The final
report links each project's PR. A current project needs no PR.

Maintenance checks local helpers and configuration and runs static checks first.
Reporting changes and verified source-reference repairs can finish without starting
the app. Live discovery, changed behavior, helper checks and runner checks still
use the app. A startup change must also prove the environment can be reused.

Recipes point to application functions. Tests and documentation supply examples
during planning. Use `/verify-<app> full` to discover and record missing behaviors.
A known defect only excuses the specific result identified in the final step.
Unexpected passes are flagged for review during the ordinary run.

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
   QA repository or include it in a batch.

To also keep attribution off the client's PRs, see
[Hide agent work from clients](configuration.md#hide-agent-work-from-clients).
