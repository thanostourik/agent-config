---
name: maintain-project-verification-skill
metadata:
  harness: "claude-code, codex, grok, cursor, gemini"
description: "Use for /maintain-project-verification-skill, or when asked to update a repo's verify skill to the current generator, including old recipes. Add all to upgrade local projects from anywhere."
disable-model-invocation: true
---

# Maintain a project verification skill

`create-project-verification-skill` generated the project's `verify-<app>` skill. The
shipped files (`SKILL.md`, `FULL.md` and the files the generator's "What you write" marks
`unchanged`) come from the generator. Everything project-specific sits in `PROJECT.md`, the
other `bin/` helpers and `features/`. So an upgrade is mostly a copy, and a script does it.
An upgrade does not record what no recipe covers yet: `/verify-<app> full` does that.

When you need me to make a choice before you can continue, use your question tool if you
have one, or ask in your reply if you don't. If the question gets no answer, ask again in
your reply and wait. Do not answer it yourself.

`<maintenance>` is this skill's folder. `<generator>` is the adjacent
`create-project-verification-skill/` folder. `<skill>` is the project's selected
`.agents/skills/verify-<app>` folder.

## Subagents

Start repair recorders with provider `{{defaults.provider}}`, model `{{defaults.model}}`
and effort `{{defaults.effort}}`, unless the user chooses otherwise. `inherit` means the
current session's. If that choice is unavailable, say so and ask before switching.

## Choose the scope

Without `all`, follow steps 1–4 in the current repository. With
`/maintain-project-verification-skill all [folders...]`, coordinate the batch
below from any directory. Never launch another batch from a worker.

1. Explicit folders replace the default search. Otherwise take all local project
   roots from the host (in T3 Code, page through `t3_project_list` for this
   environment and take each `workspaceRoot`). With no project list use the
   current directory. An empty list means no projects. Run this skill's
   `discover` executable once with all roots as separate quoted arguments.
   Each JSON line names a repository and its tracked verification skills or
   a blocked folder. It groups worktrees and duplicate clones by repository.
   A companion owns its recipes even when it covers several apps.
2. Check active maintenance jobs and open upgrade PRs in each target before
   starting. Use the target's own checkout and forge. Link existing work
   and skip that repository. Preserve all user work. For local-only
   repositories check local work and follow their own delivery rules.
3. Unless the user specifies otherwise, run up to two independent repositories
   at once. Serialize repositories sharing a device, port or service, or when
   isolation is uncertain. Start one worker per repository in an isolated
   checkout of its latest default branch.

   Send the single-project invocation as the entire first prompt. Omit
   `all`, folder names and prose. Never ask a worker to call the Skill tool
   or follow the skill file by hand.

   - In T3 Code use `t3_thread_launch` with the target's `projectId`, a
     worktree and `message` set to exactly `$maintain-project-verification-skill`.
     Local `delegate_task` cannot switch projects.
   - Elsewhere use a native agent with `$maintain-project-verification-skill`
     for Codex or `/maintain-project-verification-skill` for other tools.

   If a worker asks which skills to upgrade, select every discovered folder
   still present in that checkout. Pass along user decisions only to the
   workers they concern. If the host cannot send the invocation in the
   right checkout, do the work sequentially in separate clean checkouts.

4. Continue past failures. Collect decisions the workers need together. Wait
   for all results and give the search scope and one line per repository with
   its changes, checks, status (updated, already current, in progress or
   blocked) and PR link when available. Include discovery errors. Step 4's
   single-project closing line applies to workers only in this mode.

## 1. Run the upgrade

Follow the repository's branching conventions. Save the current commit as
the comparison base. Never merge. If duplicate sibling clones confuse
companion lookup, set the corresponding `APP_<NAME>` to the selected checkout
for the run.

With several `verify-*` skills, ask which to upgrade. Run steps 1–3 for each
selected folder, passing its path to the script. Use one comparison base
and run step 4 once for the repository.

From the repository root, run:

```bash
<generator>/references/upgrade
```

The script:

- copies the shipped files;
- converts Markdown recipes into `features/<feature>.sh` scripts;
- removes the old runner, recorder and `maintain-verify-<app>` skill;
- keeps the old files it replaced under `.cache/upgrade/` (gitignored, so they stay local);
- ends with the list of what is left for you.

It is safe to run again. Commit its changes if any. Keep the saved base even on a no-op.

## 2. Do what it lists

Do the items the script lists, in the order it lists them, and nothing else. An item with
no entry below is done as its line says. Four more items, marked "every upgrade", are
checked even when the script does not list them. Do them after the `launch.sh` items.

- **`PROJECT.md`**: write it from `.cache/upgrade/SKILL.md` and `.cache/upgrade/README.md`,
  with the sections step 3 of `<generator>/SKILL.md` names.
  - Keep every project fact: isolation, launch and cleanup behavior, sign-in, baseline
    data, helper calls, driving conventions that are specific to this project, gotchas.
  - Drop the rules the shipped `SKILL.md` already states, and everything about the old
    runner, recorders, contract maps and maintenance modes.
- **`launch.sh` idempotent**: when the run's environment is already up, a second call
  restarts the app, plus any dependency whose files changed, and recreates nothing when
  nothing changed. Keep each such dependency restart: a dependency can load files built
  from this repo, such as a sign-in theme.
  `doctor.sh` accepts the result. Keep the ownership record of `launch.sh` and its recovery
  of an interrupted launch.
- **`reloads`**: write the file, and the `VERIFY_KEEP_APP` rule of `launch.sh`, as "What a
  second `up` restarts" in `<generator>/references/lifecycle.md` says, with its proof of
  each line. Then list the folders in the Environment section of `PROJECT.md`.
- **The project's stack** (every upgrade): the repo may have an environment that
  `<generator>/references/lifecycle.md` would pick as isolated and disposable, such as
  `local-stack/stack`, while `launch.sh` builds its own. Then:
  - Make `launch.sh` and `cleanup.sh` use the stack as `lifecycle.md` says. `launch.sh`
    still starts the app in both modes, `VERIFY_APP=dev` and `VERIFY_APP=build`, as step 3
    of `<generator>/SKILL.md` says.
  - Delete the code the stack replaces: its own Compose project, port picking and source
    copies.
  - Isolation is the stack's job from then on, so a leak found later is fixed in the stack.
  - When the stack cannot start something the recipes need, stop and name it.
- **Helper waits and errors** (every upgrade): read each `bin/` helper.
  - Make its waits and error output follow the "Waits and errors" rules of the new
    `SKILL.md`, including how a helper that restarts the app waits for a real page.
  - Check that a helper that inserts rows directly follows the fixture rule in the new
    `SKILL.md`'s Data section, against the seed data or the dump.
  - `verify lint` checks only recipes, so this is the only check helpers get.
- **Folders of other repos** (every upgrade): search `PROJECT.md`, the `bin/` helpers and
  any git-ignored settings or variables file of the skill for the folder of another repo
  the app needs, such as `../backend`.
  - Replace each with the lookup that "Another repo" in `<generator>/references/lifecycle.md`
    describes, and write the repo path in `PROJECT.md` instead of the folder.
  - Delete a settings or variables file that held only such folders.
- **Local env and config files** (every upgrade): when `launch.sh` or any `start-<part>.sh`
  requires gitignored env or local config files (such as `.env`, `.env.local`, `.env.*`, or
  `application-local.*`) and does not fall back to the main clone in a worktree, update it
  as "Local env and config files" in `<generator>/references/lifecycle.md` says. Skip this
  when the skill needs no such files.
- **References to the removed scripts**: remove them. A helper that reads the old runner's
  files, such as an `observe.sh` reading `.cache/drive/<feature>/steps/`, reads
  `$VERIFY_DIR/log` and `$EVIDENCE` instead.
- **Replace test and documentation references**: follow the behavior into application
  code. Preserve its wording and step while replacing the source with the real file
  and function. Use the enclosing named component for inline handlers. Correct
  `actions.sh` if it invents names. Report ambiguous references and leave them for
  review. Never guess or drop a check. Keep old test selection until converted.
- **`# touches:`**: start subagents (in T3 Code `delegate_task` with `mode: "async"`,
  otherwise your tool's own subagent), each with up to 6 features and this prompt:

  ```
  For each feature recipe below in .agents/skills/verify-<app>/features/, list the source
  files its behavior lives in: the handlers, controllers, components, services, queries and
  migrations it exercises, as repository paths (<app>/<path> in a companion repo). Read the
  recipe, grep for the routes, commands or screens it drives, and follow them into the
  source. Files only, never folders; leave out files every feature only passes through, but
  keep a file that holds this feature's routes or handlers. Write the list on the recipe's
  one '# touches:' line, space-separated, and change nothing else. Return the
  edited feature names without running checks.
  Features: <feature> <feature> ...
  ```

  Wait for every writer before running lint in step 3.

- **`entrypoints.sh`** and **`actions.sh`**: write or correct them as step 3 of
  `<generator>/SKILL.md` says. Once `actions.sh` prints real names, cite each action
  `bin/verify uncovered` lists on the `# expects:` line whose step drives it. Leave an
  action no step drives listed.
- **`AGENTS.md`**: write its `## Verification` section (and the one in `CLAUDE.md`) from
  `<generator>/references/agents-verification.md`.
- **Android app without Maestro**: when the script reports that the skill drives an Android
  app without `maestro-version`, ask the user whether to migrate it to the generator's
  shipped `bin/maestro.sh` driver (following "For an Android app" in `<generator>/SKILL.md`),
  or keep its current driver. If they say yes, copy `maestro.sh`, write `maestro-version`,
  export `ANDROID_ADB_SERVER_PORT`, `ANDROID_SERIAL` and `MAESTRO_APP_ID` in `env.sh`,
  migrate the UI helpers and recipes to Maestro flows, and update `PROJECT.md`.
- **Features the script could not convert**: run `bin/areas > .cache/areas.txt`. Then send
  such features to repair recorders, at most 3 features each, as the Recorders section of
  the new `FULL.md` says, after step 3's `bin/verify up`. A recorder keeps the existing
  recipes.

## 3. Prove it

Keep the app off until you need it. Start with `bin/verify lint`. Resolve missing
source references against real functions as the new skill's Header rules say. Then
run `bin/verify affected --dry --base <saved commit>` and `bin/verify uncovered`.
If discovery requires a live app, start it first. Fix failed checks and repeat
selection after repairs. An error or incomplete discovery never proves a clean upgrade.

For every skill with `maestro-version`, [batch all eligible Maestro flows](#batch-all-eligible-maestro-flows)
before deciding whether the upgrade needs a live run. This applies even when the
shipped files are current, the dry run selected nothing or the profile is empty.

- When the dry run selects features, start the app with `bin/verify up`.
  Save the selection for the final run. A validated reference correction alone
  needs no drive. A production change can still select that recipe.
- For changed helpers, drive a representative caller for each changed use, including
  cold start. Include callers listed by the dry run even when it selected no recipes.
- For changes to `bin/verify`, `bin/lib.sh`, `bin/reach`, `launch.sh`, `doctor.sh`
  or `cleanup.sh`, also drive one plain feature, one marked `# alone` and one marked
  `# shares`, each when present. For startup or reuse changes run `up` twice and
  prove the second call reuses the environment.
- Start the app before any live repair, conversion or smoke check, or if impact is
  unclear. Fix the environment when `doctor.sh` stops the run. Never run
  `bin/verify all`. When no live work is needed, finish with the static checks.

Treat step-only known failures as unconfirmed. When their feature runs, use the
new skill's exact defect rule. Report unexpected passes for review without
removing the marker or driving the recipe again just to investigate it.

Repair two things before the PR:

- A driven feature that fails.
- An `# expects:` line marked not driven for a reason the new rules do not allow. Recipes
  keep reasons that were written under older rules. `bin/verify uncovered` ends with every
  such reason and its features. Check each against the Header rules in the new
  `SKILL.md`'s Recipes section. Two of them need no recorder:
  - A line for a branch no input can reach, such as a check an earlier layer always makes
    first: delete it, and list it as dead code in the report.
  - A line that waits on a timer the run cannot shorten, when `PROJECT.md` has no Timers
    section: ask me once for all such timers, as step 1 of `<generator>/SKILL.md` says.
    Write the answer into a Timers section of `PROJECT.md`. Lines left undriven by that
    answer then name the timer as their reason.

To repair them:

1. Run `bin/areas > .cache/areas.txt` when it is missing.
2. Run `bin/brief --repair-all <features>` (or `bin/brief --repair <id> <features>` for
   batches of at most 3 features) to write slim repair briefs and clear stale result files.
   Start fresh repair recorders all at once, as the Recorders section of `FULL.md` says,
   with their summary lines and those reasons. A recorder repairs the recipe, or marks a
   product defect `# known failure:`, and gives each line whose reason does not hold a step.
3. Run `bin/brief --collect` once they finish, then drive the features the recorders
   changed together in one `bin/verify <feature>...`. For any feature that still fails,
   run `bin/brief --repair-all <features>` and start a fresh repair recorder until each
   passes or fails at a known failure.

Features the upgrade cannot break are not driven, and their old failures are not this
skill's work. Repeat `bin/verify uncovered` after repairs.
Finish the focused measurements and repairs below before the final run. Recheck
Maestro recipes after edits so a repair cannot leave an eligible sequence behind.
When verification belongs to an outer review workflow, return the selection
and smoke checks to that caller. Otherwise run `bin/verify affected --base
<saved commit>` once for a live upgrade. Add outstanding named checks with
`--include`. Wait for every check before editing or starting a review.
On every exit run `bin/verify down` only for environments this upgrade started.

## 4. Ship and report

Commit and open one PR as the repository's conventions say when anything changed.
For a clean no-op report already current and skip the PR.

If step 3 was blocked, run the available static checks (`bin/verify lint`,
`bin/verify uncovered`). Push any changes and keep the PR in draft. Keep
`.cache/upgrade/` and skip the completion report. Reply briefly with:

- the draft PR link if any and one line on what is committed;
- the exact blocker;
- what you need from the user to unblock step 3.

Never end a blocked reply with `"Recipes are up to date. Nothing else to run."`

When step 3 finished, report:

- what the script changed, and what you did from its list;
- each drive with its command, number of features and time;
- for Maestro, the number of sequences batched and recipes changed, and the
  reason for each adjacent sequence left separate, grouped by reason;
- the features the recorders repaired, the expectations that now have a step, each known
  failure, and the dead code whose lines you deleted.

End the report with exactly one of these lines. When `bin/verify uncovered` listed anything
as not covered, fill in the count: "<n> entry points, actions or behaviors need coverage. Run
`/verify-<app> full` to record them." Otherwise: "Recipes are up to date. Nothing else to
run." Mention `full` nowhere else in the report: the user reads any mention as a request to
run it.

Then delete `.cache/upgrade/`. A later upgrade on this machine would otherwise take its old
files for its own and list their work again.

## Upgrading past the Playwright pause

When the upgrade adds `PLAYWRIGHT_MCP_TIMEOUT_SETTLE=0` to `bin/pw.sh`, use fresh
sessions for the affected drives in step 3. The CLI reads this setting at startup.
Check helpers and recipes for reads, reloads, absence checks and screenshots that
relied on the old 500 ms pause. Remove advice in `PROJECT.md` to wait a few frames
or an unrelated round trip. Follow the Recipes rules at the action that starts
the work and keep the original proof.

Repeat affected drives individually with slow responses. Compare timings and
failures with the previous helper. When a separate rollout includes a full suite,
check the same recipes under load. Investigate every failure even if a later
drive passes.

## Upgrading the shared queue

When an upgrade adds CPU pressure checks, keep the project's `jobs` and memory
settings. Remove stale advice in `PROJECT.md` about machine-wide job caps or
smaller suites always going first. During live proof, compare the queue waits
and active time separately. Tell the user if other projects sharing the runtime
directory still need upgrades. Older runners can bypass the shared limit.

## Batch all eligible Maestro flows

1. From the project root, list standalone calls on stderr and save a proposed
   patch for common literal flows.

   ```bash
   <maintenance>/batch-maestro <skill> > <skill>/.cache/upgrade/maestro.patch
   ```

2. Inspect every recipe in `<skill>/features/` for consecutive Maestro calls,
   including cases the patch and lint miss. Use "Android batches" in the
   generated `SKILL.md`. Group each longest safe sequence, including multiple
   sequences in one recipe, calls within a step and calls adjoining existing
   batches. Keep shell setup in its original step. Never cross a shell command,
   condition, evidence move, actor change or other boundary that requires
   separate launches. Check for shell expansion, relative paths, duplicate
   screenshot names and state shared between flows.
3. If any sequence qualifies, run `bin/verify up` and save a warm baseline
   for every recipe to convert, including its profile, step order, assertions,
   failures and evidence. Reuse matching measurements. Review the patch against
   the original shell context. Remove unsafe hunks and run
   `git apply <skill>/.cache/upgrade/maestro.patch` if the patch is nonempty.
   Convert remaining eligible sequences yourself. Keep every expectation, label,
   intent, command, timeout and screenshot in order. Never sample by duration
   or drop a conversion because timing is noisy.
4. Repeat lint and dry selection. Drive every converted recipe by name on the
   same inputs and compare the baseline, including Maestro calls and active
   time. Resolve differences in proof or failure location before finishing.
   Rerun the helper. Finish only when every remaining sequence has a concrete
   reason to stay separate. If conversion or proof is blocked, follow the
   blocked path in "Ship and report". Respect explicit user scope limits.

## Optimize expensive recipes

During step 3 of each live upgrade, including each skill in a batch, do this before
teardown. This section covers additional optimizations after mandatory Maestro
batching. Follow the user's scope. A clean no-op or static-only check stays static.
A timing hint alone never requires a launch, a recipe edit or a PR.

1. Rank candidates by active time from `bin/verify --profile` and the upgrade
   hints. Without history, use the first required smoke checks. Count setup,
   queue time, driver invocations and the slowest steps separately. Maestro
   timings include UI work and waits. Measure a minimal flow to estimate
   startup. Avoid attributing the entire call to startup.
2. Before editing, save each candidate's expectations, negative checks,
   evidence and selection reasons. Drive it twice on the warm stack with
   the same actor, fixtures, job settings and comparable load. Reuse matching
   measurements. Save each profile and evidence separately. A drive replaces
   the previous evidence.
3. Wait for the drives to finish. Split independent outcomes into separately
   runnable recipes. A display or label change should exercise its route
   without replaying rejection, timeout and recovery. Keep every expectation
   tied to the step and function that proves it. Share navigation and setup
   selectors in project helpers. Keep one real setup path. Use existing
   isolated fixtures to reach later states directly.
4. Reuse sessions only for the same actor when sign-in is outside
   the behavior. Replace arbitrary waits with observable results. Use the
   project's approved timer controls or seed a nearly expired record when
   the app uses its timestamp. Prove both sides of the boundary. Keep real
   waits in dedicated timer cases when no control exists. Never change
   production settings, concurrency, assertions or timeouts to claim a gain.
5. Repeat the two measurements on the same inputs after editing. Compare
   the median for each changed path and the combined cost of all split
   cases, including repeated setup. Check cold startup separately. Compare
   the full expectation list, failures, negative checks and saved evidence.
   Keep only repeatable gains with equivalent proof. Remove only your own
   unsuccessful optimizations.
6. Lint and inspect selection again. In a mobile project compare a label
   change, a timer change and a representative multi-screen change using
   existing diffs when available. Measure the first run without cached
   passes separately from a repeat. Include named checks in the total.
   Report what ran, what reused proof, remaining slow steps and any missing
   measurements. Never claim a gain from a dry run.
