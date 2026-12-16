# Versioning

## Three numbers

| Number | Example | Changes | Who sets it |
|---|---|---|---|
| Release | `1.4.0` | On every release, updates included | `--bump` |
| Runtime | `4` | With every new native build, per platform | The release script |
| Build number | `57` | With every build | EAS |

The release is what people see and what the Git tag holds. The runtime says which updates
an installed app can run. An update reaches only the apps with the same runtime.

Preview and production share one runtime sequence per platform. A promoted build normally
keeps the runtime that was tested in preview.

## What a release does

1. Takes a lock on GitHub, so that no other release or promotion can run.
2. Checks that the working tree is clean and that local `main` equals `main` on GitHub.
3. Installs the locked dependencies and reads tags, releases and builds from the servers.
4. Decides between a build and an update.
5. Commits the version, the runtimes and this decision as `chore(release): v1.4.0` and pushes
   it to `main`. If the commit or the push fails, it undoes only its own changes and stops.
6. Builds, then publishes updates. It waits for every build.
7. Creates the tag and the GitHub Release on that commit, then removes the lock.

A promotion changes no version and no branch. It copies the tagged commit to a temporary
folder, installs that commit's dependencies, and builds or updates the production variant
from there.

## Build or update

With `--delivery auto`, the script compares the app's native fingerprint with the one of the
last released build on the same channel and platform.

| Situation | Result |
|---|---|
| No released build yet | Build with a new runtime |
| Fingerprint changed | Build with a new runtime |
| Fingerprint unchanged | Update on the same runtime |
| `--delivery runtime` | Build with a new runtime |
| Promotion, and the tag's runtime is newer than production's | Production build with the tag's runtime |

Use `--delivery runtime` when a build is needed although the fingerprint cannot show it:

- a build setting in `eas.json` changed, such as the build image
- a new iPhone was registered and needs an ad hoc build that includes it
- the last build expired on Expo, so nobody can install it any more

A promotion of a forced build also builds, because the tag's runtime is newer than production's.

## Where the state lives

- `mobile-release.json` on `main` holds the current version, the runtimes and, under `release`,
  the options and plan of the last release.
- Each GitHub Release holds its channel, delivery, runtime, fingerprint and Expo links, in a
  hidden comment above the table. Editing the notes around that block is safe. When the
  current version's release has lost the comment, the script stops before it sends anything
  and asks for the comment back.
- A version with a `release` key but no matching GitHub Release is unfinished. Commit messages
  play no part in this.
- EAS holds the builds and updates. Their message names the tag, channel and commit, which is
  how a retry recognizes them.

## After a failure

Run the same command again, or the command without options. It finishes the same version:

- It always releases the version's own commit. When `main` has newer commits, it works in a
  temporary folder with that commit's dependencies, and the newer commits wait for the next
  release.
- It keeps finished builds, waits for running ones and does not publish an update twice. Only
  what failed or is missing runs again.
- It refuses options that differ from the ones the version was started with. The workflow form
  always sends every input, so a retry there needs the same inputs or **Re-run jobs**.

Stopping with Ctrl+C is safe. Started builds continue on Expo, and the next run picks them up.
A failed promotion works the same way. It keeps its plan in the GitHub Release.

### A version that cannot be finished

If the version's commit itself is broken, retrying builds the same broken code. Give the
version up: on `main`, remove the `release` key from `mobile-release.json`, keep the rest, and
commit it together with the fix. The next release takes the next number, and the given-up
version never gets a tag. If one platform already got an update, the next release replaces it.

### A leftover lock

The lock is the Git ref `refs/mobile-release/lock` on GitHub. Every run removes it at the end,
also after an error or Ctrl+C. Only a killed process, a lost connection or a canceled GitHub
job can leave it behind. The next run then names who started it and when. Make sure that run
is really over, then remove the lock and run the command again:

```sh
git push origin --delete refs/mobile-release/lock
```

A build that is still running on Expo does not matter, because the next run continues it.
