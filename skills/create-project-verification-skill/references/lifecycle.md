# Isolation, ownership and cleanup

Goal: verification never changes what the developer uses. That means their running
services, data, sessions and configuration. The generated skill's `PROJECT.md` states how
these rules apply to the project. The lifecycle scripts `bin/launch.sh`, `bin/doctor.sh`
and `bin/cleanup.sh` carry them out.

## Choose the isolation level once

Pick one level while generating. Write it into the Isolation section of `PROJECT.md` as
`Isolation level: <level>`, with one line on why.

- **full** (default): every run uses an environment that verification owns.
- **shared**: the project cannot create an owned environment, and the user approved named
  shared resources.
- **checks-only**: no live driving. The skill names the focused tests, lint and type checks
  to run instead. Live steps are reported `blocked: no isolation`.

Isolation never blocks the work. Find every way the project runs an environment, such as
`local-stack/stack`, a dev script, a compose file, a devcontainer or DDEV. Note for each
whether it is isolated and disposable, or shared. In a companion repo, look in the app
checkouts. Take the first case that applies:

- **State in a folder or file the app takes from a flag or variable** (a CLI's data folder,
  a server's database file and port): point it at a folder the run owns, at level `full`.
  Set `HOME` for the run too when the app may fall back to it.
- **Isolated and disposable:** use it at level `full`, and name it in the report. Ask only
  when there are several. `local-stack/stack` is the model, with its Compose project label
  as the ownership marker:
  - `launch.sh` runs `local-stack/stack up --stubs --name "$VERIFY_RUN_ID"`, plus the
    `--mode` options the features need. With `VERIFY_APP=build` it adds `--app`. With
    `VERIFY_APP=dev` it starts the developers' dev command on the host, with that run's
    stack values.
  - `cleanup.sh` runs `local-stack/stack destroy --name "$VERIFY_RUN_ID"`. Then it removes
    both registry files, `<stack>-<run id>.json` and `<stack>-<run id>.lock` under
    `~/.local/state/local-stacks/`, of that stack and of every stack it started for a
    dependency, and checks that none remains.
- **Not isolated:** say what it shares, such as "`dev.sh` gives each branch its own stack
  but still sends real emails". Use it at level `shared` only when the user approves.
- **None, or the user declines:** ask the user to start the app and say where it answers.
  Their running app is then the approved resource of level `shared`. When
  `/create-project-local-stack` is installed, name it in that question as the way to reach
  `full` later.
- **The user cannot run the app either:** level `checks-only`.

Build a setup yourself only when the user asks, as part of the repo, never inside the verify
skill's `bin/`. Never use a running developer instance without the user's approval.

## Another repo

Where another developer keeps a clone is not this project's fact. So no file holds the
folder of another repo the app needs: not a committed one, not a git-ignored settings
file, not a local variables file. Only the run's own record may hold the folder it found,
and `cleanup.sh` deletes that record.

- When `local-stack/stack` starts that repo, its own lookup finds the clone. Pass nothing.
- Otherwise `launch.sh` finds it the same way on every run. It looks in the folders next to
  this repo's main clone, so it works the same from every worktree. The main clone is the
  folder that holds `git rev-parse --path-format=absolute --git-common-dir`. It takes the
  main clone whose git remote ends in the repo path `PROJECT.md` names. A worktree never
  counts: its `.git` is a file, not a folder.
- When there is no such clone, or more than one, `launch.sh` stops. It names the repo and
  says to clone it next to this one.

## Local env and config files

When the app cannot run with stubs alone and needs gitignored env or local config files
(such as `.env`, `.env.local`, `.env.*`, or `application-local.*`), a fresh git worktree
does not have them, and agent hooks may block agents from reading them directly.

- `launch.sh` (and any `start-<part>.sh`) handles them itself. When a required file is
  missing in this checkout and this checkout is a worktree, copy or read it from the main
  clone (the folder holding `git rev-parse --path-format=absolute --git-common-dir`),
  without modifying the main clone and without printing the file's contents.
- When the file is missing in the main clone too, stop and print the repo's bootstrap step
  (such as its setup script or `.env.example` instructions).
- Never ask an agent to read secret files while generating `launch.sh`: read `.env.example`
  or the source code for required variable names instead.

## Ownership

The ownership record in `.cache/` lists what the run created. An environment is **owned**
when the record lists it and each of its resources carries a marker the project can check:

- a compose project name;
- a container label;
- a data directory path;
- a port the run picked;
- an environment variable with the run id on each process (check it in
  `/proc/<pid>/environ`), plus recorded process-group ids.

A local URL, a branch name or a separate container project name is not a marker.

- Use the environment the user chose. Do not invent a second mechanism next to it.
- A run's environment lives from `bin/verify up` to `bin/verify down`, usually one task. A
  second `bin/verify up` reuses it when every marker still checks out. It restarts the
  app, plus any dependency whose files changed, and recreates nothing when nothing
  changed ([What a second `up` restarts](#what-a-second-up-restarts)). Recipes create
  their own data, so no reseed is needed.
- Anything not owned is off limits: never attach to it, change it, reset it or stop it. If
  a required port or resource is occupied, report a blocker.
- If ownership is uncertain, report a blocker. Never wipe an environment to hide missing
  cleanup.

## Before the first start

- Trace where startup and driving can send writes: dependencies, gateways, storage, email,
  background jobs. Point them at disposable destinations or disable them. Check the
  effective configuration.
- Record what exists before the run and how to restore it.
- Note the success paths that isolation makes unreachable. A disabled dependency's error
  path does not prove its success path.
- A run never takes the project's default ports (such as 3000, 5432, 8080), even when they
  are free. The developer's own tools, such as a backend started in an IDE, connect to
  them and would write into the run. Check the stack's port choice before the first start.
  Take ports the run picks, or the stack's spare-port option. When the stack has none, add
  one to it as part of the repo.
- When the app hard-codes a port or host that collides with the developer's, override it
  from outside, never in the app: a property or environment variable at start, or a small
  proxy in the run's stack.
- Inspect startup commands for side effects on files, data and processes. After choosing
  isolation and cleanup, launch once and compare against the recorded original state.
- If the app reloads when any file of the checkout changes, not only its own source, run
  it with watching off or from a copy under `.cache/`. Recorders save recipes inside the
  checkout while the app runs, and every save would reload the app under the other
  features. A reload you cannot avoid means asking the user.
- A stub for an outside service the app calls, such as a sign-in provider, belongs in the
  skill's `bin/` and runs inside the run's environment.

## Lifecycle

- Register every resource in the ownership record as it is created, before waiting for
  readiness. Cleanup then works after a partial startup.
- Every run restores the original state on success, failure and interruption:
  - It removes its own data, sessions, files, databases, containers, volumes and networks.
  - It stops its recorded processes, never by process name.
  - It restores changed configuration.
  - Resources that existed before stay untouched. Evidence stays.
- Write the exact cleanup commands for this project, with failure handling, into the
  lifecycle scripts.
- After an abrupt kill, recover only resources the ownership record proves the earlier run
  left. Do this before checking that required resources are free.
- If cleanup fails, keep the ownership record, and report what remains and how to finish.
  Do not claim completion.

## What a second `up` restarts

A second `bin/verify up` restarts the app, so no feature runs the code from before an
edit. That restart is wasted when the app's dev command reloads changed files by itself.
The skill's `reloads` file says what it reloads:

- Each line is a folder, relative to the repository root, whose every file the dev command
  reloads by itself, such as `apps/web/src/`. In a companion repo a line starts with the
  app's name, such as `shop/src/`.
- Leave out everything else: a lockfile, a framework or build config, an env file,
  generated code, the source of another service. A changed file that no line covers
  restarts the app. So a missing line costs a restart, and a wrong line makes features run
  old code.
- A dev command that reloads only when a request arrives, or only after a compile step,
  reloads nothing here: a job or a queue consumer would still run the old code.
- Write the file empty when the dev command reloads nothing. An upgrade asks for the file
  while it does not exist.
- Prove each line before you keep it, on a run that uses the dev command. Edit a file
  under it so that a page, a response or an output changes, and run `bin/verify up`. Its
  `up:` line must say `no app restart`, and the app must serve the change. Undo the edit,
  and remove a line that fails. In a companion, edit a copy of the app checkout and point
  `APP_<NAME>` at it.

The runner compares the checkouts' files with those of the last successful `up`. It calls
`launch.sh` with `VERIFY_KEEP_APP=1` when every changed file is a recipe or under a line of
`reloads`, and the main copy runs the dev command. `launch.sh` then leaves a running app
alone and does everything else as usual: it starts an app that died, restarts the
dependencies whose files changed, waits, and signs in. Lanes run the production build and
never get it.

These dev commands ran on a real project. Add a row only after its proof passed on one:

| Dev command | `reloads` |
| --- | --- |
| `next dev` | the app's own source folders: `app/`, `pages/`, `src/` and `public/`, whichever exist |
| `./mvnw spring-boot:run` | empty |

For any other dev command, list the folders you expect it to reload and keep the ones
whose proof passes.

## Shared level

Use it only when the user chose it. Build these rules into the generated skill: `PROJECT.md`
states them, and the lifecycle scripts carry them out.

- The approved resources are listed by name in the Isolation section of `PROJECT.md`.
  Nothing else is touched.
- Drive with `--jobs 1`, and never while anyone else is using the resource.
- Reads are free. Writes go only to fixtures the run creates, named `verify-<feature>-`,
  and removed in cleanup.
- `doctor.sh` checks that the targeted resources are the approved ones, for example the
  right host and database name, and refuses anything else.
- A step that needs a write outside a marked fixture, or a resource that is not on the
  approved list, asks the user first and names the resource.
- Deployed and remote services are never eligible. Report those steps blocked.
- When the user runs the app, `launch.sh` only checks that it answers where the user said.
  `cleanup.sh` removes the run's fixtures, but never stops the app or touches its other
  data.
- Every report is labeled `lower confidence: shared <resources>`.
