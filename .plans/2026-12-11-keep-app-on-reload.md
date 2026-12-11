# Keep the app running on `verify up` when its dev server reloads the change

## Problem

While fixing something, an agent repeats one loop: edit code, run `bin/verify up`, drive
the feature of the change. Since the stale-code fix, a second `verify up` restarts the app
every time, whatever the framework. That fix was needed: a JVM backend kept running the
code from before an edit, and features passed against old code.

For a dev server that reloads changed source by itself (Next.js, Vite, Metro), the restart
is wasted. Two generated skills that both run `next dev` show the cost:

| What a second `verify up` does | Median time |
| --- | --- |
| Checks the dev server and keeps it | 4 s |
| Stops the dev server, starts it, signs in again | 70 s |

An agent pays that on every round of the loop, usually three to five times per task.

## Goal

A second `verify up` keeps the app when its dev server already runs the edited code, and
restarts it in every other case. A project where nothing reloads behaves exactly as today.

The old rule ("restart only what a code change needs") left the judgement to each
project's hand-written `launch.sh`, and one got it wrong. This design moves the decision
into the shipped runner and makes restart the default.

## Design

### The project lists what its dev server reloads

A new optional file in the skill folder, next to `jobs` and `lanes`:

```
reloads
```

Each line is a folder, relative to the repository root, whose every file the dev command
reloads by itself, such as `apps/web/src/`. In a companion repo each line starts with the
app's name, such as `shop/src/`, the way `# touches:` lines name files there.

- No file: the runner behaves as today. The upgrade asks for the file once.
- An empty file: the project decided that nothing reloads, such as a JVM backend.
- It is an allow-list. A changed file that no line covers, such as a lockfile, a framework
  config or an env file, means restart. A missing line costs a restart, never stale code.

### The runner decides, `launch.sh` obeys

`bin/verify up` already records a fingerprint of every file after a successful `up`
(`.cache/up-files`). A second `up` compares the files now with that record. It sets
`VERIFY_KEEP_APP=1` for `launch.sh` when all of these hold:

- the run is already up and the copy runs in `dev` mode (lanes run the production build
  and never get it);
- `reloads` has at least one line;
- every file changed since the last successful `up` is under a line of `reloads`, or is
  a recipe (`features/`).

`launch.sh` gets one new rule: with `VERIFY_KEEP_APP=1`, and the app's process alive, it
does not stop or start the app. Everything else in it runs as before: dependency
restarts, health waits, sign-in. A dead app is started as usual.

The `up:` line says what happened, so the agent and `verify-time` can see it:

```
up: verify-1a2b3c (no app restart: its dev server reloads the changed files)
```

`doctor.sh` still runs after `launch.sh`, so a dev server stuck in an error state fails
`up` the way it does today.

### The generator knows the frameworks

The agent does not guess what reloads. `references/lifecycle.md` gets a short table, and a
row is added only after it ran on a real project, as for the entry-point list:

| Dev command | `reloads` |
| --- | --- |
| `next dev` | the app's source folders (`app/`, `pages/`, `src/`, `public/`, whichever exist) |
| `spring-boot:run`, `bootRun` | empty |

For a dev command the table does not name, the agent lists the folders it believes reload
and keeps only the ones that pass the proof below. A dev command that reloads only when a
request arrives, or only after a compile step, gets an empty file: a job or a queue
consumer would still run the old code.

A single yes or no per framework is not enough, for two reasons:

- A reloading dev server still needs a restart after some edits, such as a lockfile or an
  env file. Listing folders makes those restart by default.
- One repository can hold a reloading frontend next to a backend, a shared package or a
  theme another service loads. Each folder gets its own answer.

### What the fingerprint cannot see

The fingerprint covers tracked files and untracked files git does not ignore. A change to
an ignored file, such as a local env file, is invisible. The skill text tells the agent to
run `verify down` first after changing one, as it already does for an edited migration.

### The generator proves the list

Step 3 of the generator writes `reloads` and the `launch.sh` rule. Each line is proved
before it stays: edit a file under it so a page or response changes, run `verify up`,
confirm the app serves the change and the `up:` line says no app restart, then revert the
edit. A line that fails the proof is removed. The proof is stated once, with the `reloads`
rules in `references/lifecycle.md`, so quick mode and upgrades follow it too.

`PROJECT.md`'s Environment section lists the folders, next to the dependency restarts it
already lists.

### Upgrading existing skills

The upgrade script lists one item while `reloads` does not exist: write the file (empty
when the dev command reloads nothing), add the `VERIFY_KEEP_APP` rule to `launch.sh`, and
prove each line as above. `maintain-project-verification-skill` describes the item.

## Files

- `skills/create-project-verification-skill/references/verify`: compute the changed files
  before `launch.sh`, set `VERIFY_KEEP_APP`, print the `up:` note.
- `skills/create-project-verification-skill/SKILL.md`: the `launch.sh` rule, the `reloads`
  file, the `PROJECT.md` line.
- `skills/create-project-verification-skill/references/lifecycle.md`: what a second `up`
  does, the `reloads` rules with their proof, and the framework table.
- `skills/create-project-verification-skill/references/verify-skill.md`: what a second
  `up` does, and the ignored-file rule.
- `skills/create-project-verification-skill/references/upgrade` and
  `skills/maintain-project-verification-skill/SKILL.md`: the upgrade item.
- `docs/verification.md`: one sentence in the `up` row.

## Out of scope

- Setting up hot reload where the developers' dev command has none, such as adding Spring
  DevTools.
- Changing when agents run `verify up`. They still run it after every code change.

## Verification

In a throwaway project with a fake app whose `launch.sh` logs each start:

1. First `verify up` starts the app.
2. Edit a file under a `reloads` line, `verify up`: no new start, the `up:` line says no app restart.
3. Edit a file outside every line, `verify up`: the app restarts.
4. Kill the app, edit a file under a line, `verify up`: the app starts.
5. Empty `reloads`, then no `reloads`: every `up` restarts, as today.
6. `verify up --lanes 1`: the lane's `launch.sh` never sees `VERIFY_KEEP_APP`.

Then `python -m unittest discover -s tests` and `./sync --apply --home <temp>`.
