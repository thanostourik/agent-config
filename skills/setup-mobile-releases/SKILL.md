---
name: setup-mobile-releases
description: "Use when creating an Expo mobile app, or when asked to set up, audit or update how an Expo app is versioned, built, released or distributed outside the app stores: EAS internal builds, over-the-air updates, preview and production channels, or the Mobile release and Mobile promote GitHub workflows."
---

# Set up mobile releases

Gives an Expo app two GitHub workflows that a person starts by hand. **Mobile release**
makes a new version from `main`. **Mobile promote to production** ships a tested preview
version to production. Expo hosts the builds and updates. Android gets an APK and iOS an ad
hoc build, so nothing goes through the stores.

## Choose the mode

| Mode | When | Changes files? |
|---|---|---|
| Setup | The app has no release workflows, or is being created | Yes |
| Audit | The user asks to check, review or explain the release setup | No |
| Update | The app has these workflows and the files in `assets/` are newer | Yes |

For an existing app, the repository's own instructions come first. Keep its profile names,
version source, variants and package manager. An explicit choice by the user overrides any
default here. If the app already releases another way, such as through the stores, ask
before replacing that.

Read [integration-contract.md](references/integration-contract.md) in every mode. Read
[versioning.md](references/versioning.md) for how a release becomes a build or an update and
what happens after a failure. Read [distribution.md](references/distribution.md) for
accounts, credentials, installing and rollback.

## Limits

Setup only changes files in the repository. Never do these on the user's behalf unless they
ask for that exact step:

- start a workflow, `eas build`, `eas update`, or create a tag or release
- create or link an EAS project, or change EAS variables, credentials or devices
- set the `EXPO_TOKEN` secret or read `.env` files, keys and credentials

## Setup

1. Read the app's `package.json`, app config, `eas.json`, existing workflows, Git tags and
   `.gitignore`. Find the app folder, the last version and any runtimes already in use. Stop
   and ask if `android/` or `ios/` is committed, because the contract needs generated
   native projects.
2. Copy the files in the contract's table from this skill's `assets/`. Merge `eas.json`,
   `fingerprint.config.js` and the app config into what the app already has.
3. Set the four `env` values in both workflows. Match the Node version to the app. Add the
   repository's own checks, such as type checking, after the install step in
   `mobile-release.yml`.
4. Install missing dependencies with `expo install`. Show the release and the runtime in the app.
5. Adapt `assets/mobile-releases.md` into the repository's docs and link it from the README.
6. Run the checks below.
7. Give the user the one-time steps from
   [distribution.md](references/distribution.md#one-time-setup) that still apply, in order.

Everything written to the repository must stand on its own. Do not mention this skill or
another repository in it.

## Check the result

Nothing here contacts EAS or publishes anything. `<skill>` is this skill's folder.

```sh
node <skill>/scripts/check-app-config.mjs <app folder> [preview profile] [production profile]
```

It needs the app's dependencies installed. It fills in `mobile-release.json` for a
moment and restores it, so do not edit that file meanwhile. It confirms that version and
runtimes reach the app config and that a new version alone does not change the native
fingerprint.

If the project already has fakes for `eas` and `gh`, put them first on `PATH` and run
`mobile-release.mjs` with them in a temporary clone: a first release, an update and a
promotion. Never run it with the real commands, because it publishes. Without fakes, leave
the release flow for the first real release. Do not add tests or fakes to the repository
unless the user asks.

Then run `actionlint` on both workflows if it is available, and the repository's type check.
EAS environment variables, credentials and real builds stay unchecked until the first
release. Say so in the report.

## Audit

Change nothing, the app's config included. `check-app-config.mjs` writes to
`mobile-release.json`, so run it only on a temporary copy of the repository. Compare the app
with the contract and report each difference with its file, what goes wrong because of it,
and the fix. Look especially for:

- a per-release value in `extra` or a plugin option, which makes every release a new build
- a variable set in both profile `env` and the EAS environment
- a release profile without a channel or environment, or two profiles with the same channel
- a version or build number set outside `mobile-release.json`
- workflows that run on push, or that upload builds or download links to GitHub
- a changed copy of `mobile-release.mjs`

## Update

1. Audit first.
2. Replace `mobile-release.mjs` with the current file. Compare both workflows with the
   current ones and keep the app's `env` values, versions and added steps.
3. Keep `mobile-release.json`, the app identifiers, the tag prefix and existing releases.
   The release script reads earlier releases to find the installed runtimes.
4. Run the checks above.
