---
name: setup-mobile-releases
description: "Use when creating an Expo mobile app, or when asked to set up, audit or update how an Expo app is versioned, built, released or distributed outside the app stores: the mobile:release and mobile:promote commands, EAS internal builds, over-the-air updates, or preview and production channels."
---

# Set up mobile releases

Gives an Expo app two commands that run on the user's machine. `mobile:release` makes a new
version from `main`. `mobile:promote` ships a tested preview version to production. Expo
hosts the builds and updates. Android gets an APK and iOS an ad hoc build, so nothing goes
through the stores. Two optional GitHub workflows run the same commands.

## Choose the mode

| Mode | When | Changes files? |
|---|---|---|
| Setup | The app has no `mobile:release` command, or is being created | Yes |
| Audit | The user asks to check, review or explain the release setup | No |
| Update | The app has these commands and the files in `assets/` are newer | Yes |

For an existing app, the repository's own instructions come first. Keep its profile names,
variants, versions and package manager. An explicit choice by the user overrides any
default here. If the app already releases another way, such as through the stores, ask
before replacing that.

Read [integration-contract.md](references/integration-contract.md) in every mode. Read
[versioning.md](references/versioning.md) for how a release becomes a build or an update and
how to recover after a failure. Read [distribution.md](references/distribution.md) for
accounts, credentials, installing and rollback.

## Limits

Setup only changes files in the repository. Never do these on the user's behalf unless they
ask for that exact step:

- run `mobile:release`, `mobile:promote`, `eas build` or `eas update`, start a workflow, or
  create a tag or release
- create or link an EAS project, or change EAS variables, credentials or devices
- sign in anywhere, set the `EXPO_TOKEN` secret, or read `.env` files, keys and credentials
- disable or change the repository's existing workflows or branch rules

## Setup

1. Read the app's `package.json`, app config, `eas.json`, Git tags and `.gitignore`. Find the
   app folder, the last version and any runtimes already in use. Stop and ask if `android/`
   or `ios/` is committed, because the contract needs generated native projects.
2. Read the existing workflows and find out
   [what a release would start](references/integration-contract.md#existing-workflows).
   Tell the user before choosing the tag prefix.
3. Copy the files in the contract's table from this skill's `assets/`. Merge `eas.json`,
   `fingerprint.config.js` and the app config into what the app already has.
4. Fill in `mobile-release.config.json` and add both commands to `package.json`.
5. Add the two [workflows](references/integration-contract.md#workflows) unless the user does
   not want them. The commands work without them.
6. Install missing dependencies with `expo install`. Show the release and the runtime in the app.
7. Adapt `assets/mobile-releases.md` into the repository's docs. Add the
   [README and agent instructions](references/integration-contract.md#readme-and-agent-instructions).
   Without the workflows, leave out what the docs say about them.
8. Run the checks below.
9. Give the user the one-time steps from
   [distribution.md](references/distribution.md#one-time-setup) that still apply, in order.

Everything written to the repository must stand on its own. Do not mention this skill or
another repository in it.

## Check the result

Nothing here contacts EAS or publishes anything. `<skill>` is this skill's folder.

```sh
node <skill>/scripts/check-app-config.mjs <app folder>
```

It needs the app's dependencies installed. It fills in `mobile-release.json` and the version
files for a moment and restores them, so do not edit them meanwhile. It confirms that version
and runtimes reach the app config and that a new version alone does not change the native
fingerprint.

Also run:

- `mobile:release --help` through the app's package manager, which only prints the options
- the `install` command from the settings, to confirm that the lockfile is up to date
- `actionlint` on both workflows, if they exist and it is available
- the repository's type check

Never run a release to test the setup, because it publishes. If the project already has
fakes for `eas` and `gh`, use them in a temporary clone whose `origin` is a local
repository. Do not add tests or fakes unless the user asks. EAS variables, credentials and
real builds stay unchecked until the first release. Say so in the report.

## Audit

Change nothing. `check-app-config.mjs` writes to the version files, so run it only on a
temporary copy of the repository. Compare the app with the contract and report each
difference with its file, what goes wrong because of it, and the fix. Look especially for:

- a per-release value in `extra` or a plugin option, which makes every release a new build
- a version or build number set outside `mobile-release.json`, or a version file missing
  from `versionFiles`
- a variable set in both profile `env` and the EAS environment, or only in `.env`
- a release profile without a channel or environment, or two profiles with the same channel
- an EAS CLI without a pinned version
- existing workflows that do something unwanted on the release commit, tag or GitHub Release
- release workflows that run on push, do anything other than call the two commands, or upload
  builds or download links to GitHub
- a changed copy of `mobile-release.mjs`

## Update

1. Audit first.
2. Replace `mobile-release.mjs` with the current file. Compare the settings and, if the app
   has them, the workflows with the current ones. Keep the app's own values and added steps.
3. Keep `mobile-release.json`, the app identifiers, the tag prefix and existing releases.
   The release script reads earlier releases to find the installed runtimes.
4. Run the checks above.
