# Mobile releases

We release the app with a command on our own machine, and Expo hosts the builds and updates.
Nothing is released automatically.

## Before your first release

You need Node.js 22 or newer, pnpm, the [GitHub CLI](https://cli.github.com/), push access to
`main` and access to the app's Expo project. Sign in once:

```sh
gh auth login
pnpm dlx eas-cli@28.3.1 login
```

## Make a release

Start on `main`, without local changes and up to date with GitHub:

```sh
git switch main
git pull
pnpm mobile:release
```

This makes a patch release for Android testers. Add options for anything else:

```sh
pnpm mobile:release --bump minor
pnpm mobile:release --bump minor --platform both
pnpm mobile:release --platform ios --delivery runtime
pnpm mobile:release --channel production
```

| Option | Values | Default | Meaning |
|---|---|---|---|
| `--bump` | `patch`, `minor`, `major` | `patch` | Which part of the version goes up |
| `--delivery` | `auto`, `runtime` | `auto` | `auto` sends an update when the native app is unchanged and otherwise makes a build. `runtime` always makes a build |
| `--channel` | `preview`, `production` | `preview` | `preview` for testing, `production` for everyone |
| `--platform` | `android`, `ios`, `both` | `android` | Which phones get it |

With npm, put `--` before the options: `npm run mobile:release -- --bump minor`.

The command commits the new version to `main`, for example `chore(release): v1.5.0`, and
pushes it. Then it builds or updates, and creates the Git tag and a GitHub Release with links
to Expo. A build can take a while, and the command waits for it.

You can edit the notes of a GitHub Release, but keep the hidden comments that start with
`<!-- mobile-release:` and the table between them. The next release reads them.

## Promote to production

Test the preview release on a phone. Then promote its tag:

```sh
pnpm mobile:promote v1.5.0
```

Production gets the same code with the production settings. Add `--delivery runtime` to force
a new build. You do not have to be on `main`, and your local files stay untouched.

## Install

Open the **Build** link in the GitHub Release on your phone. Releases marked "Over-the-air
update" reach installed apps on their own, after the app is started twice. Releases marked
"New build" must be installed from the link. iPhones must be registered on Expo first.

## Versions

- The release, such as `1.5.0`, goes up every time.
- The runtime, such as `4`, goes up with each new build. Updates reach only apps with the
  same runtime.

Both are shown in the app. The command fills in `mobile-release.json` and the version in
`package.json`, so do not change them for a release.

## Builds for development

For work on native code, make a development build in the app folder:

```sh
pnpm dlx eas-cli@28.3.1 build --profile development --platform android
```

Do not run `eas build` or `eas update` for preview or production. They skip the version and
runtime checks. Use `pnpm mobile:release --delivery runtime` to force a build.

## When something goes wrong

**A release or promotion stopped or failed.** Fix the cause, such as a missing sign-in, and run
the same command again. It finishes the same version and does not repeat what already worked.
It uses the version's own commit, even if `main` has newer ones. Do not install a build that
has no GitHub Release.

**"... is unfinished and was started with ...".** An earlier release did not finish. Run
`pnpm mobile:release` without options to finish it, then start yours.

**Give up a version that can never work**, for example because its code does not build. A
retry builds the same commit, so a fix on `main` does not reach it. On `main`, remove the
`release` part from `mobile-release.json`, commit that with the fix, push and release again.
The broken version's number is skipped. If a promotion cannot work, just release a fixed
version and promote that one.

**"... lost its hidden mobile-release comment".** Someone replaced the release notes. Put the
comments and the table back from a copy of the old notes. Without a copy:

1. Check on Expo that the version's builds and updates are there. Keep its tag and GitHub
   Release as they are.
2. On `main`, remove the `release` part from `mobile-release.json`, then commit and push that.
3. Add `--delivery runtime` to the next release on the same channel and platforms. The command
   no longer knows which build those phones have, so it needs a new one.

That version can no longer be promoted, so promote the next one. If it was already in
production, add `--delivery runtime` to that promotion too.

**"Another release is running".** Wait for it. If that run was killed, its lock stays on
GitHub. Make sure that the run is really over, remove the lock and run your command again:

```sh
git push origin --delete refs/mobile-release/lock
```

**"GitHub refused the push to main".** Either someone pushed meanwhile, so run `git pull` and
try again, or a rule protects `main`. Then someone who may push to `main` has to release.
Nothing was built or released.

**An update is bad.** In the app folder, run
`pnpm dlx eas-cli@28.3.1 update:rollback <group ID>`. The ID is the last part of the Update
link in the release. Then fix it on `main` and release again.

**A build is needed although `auto` sends an update.** Use `--delivery runtime`. This is needed
after registering an iPhone or when a build expired.

## GitHub Actions

Releasing from your machine does not need GitHub Actions. The pushed commit, the tag and the
GitHub Release can still start this repository's other workflows, like any other push.

**Actions > Mobile release** and **Actions > Mobile promote to production** run the same
commands on GitHub for people who cannot release from their machine. Choose **Run workflow**
and keep the branch on `main`. They sign in to Expo with the `EXPO_TOKEN` repository secret and
to GitHub with the built-in token. Both workflow files can be deleted without affecting the
commands.

To retry a failed run, use **Re-run jobs**, or start a new run with the same inputs. The form
sends its defaults too, so a run with other values is refused.
