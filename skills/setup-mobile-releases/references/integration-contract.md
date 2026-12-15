# Integration contract

What an Expo app must provide so the shipped workflows and script run unchanged.
Adapt the app to this contract. Change the shipped files only where this page says so.

## Files in the app's repository

| Path | From | Change it? |
|---|---|---|
| `.github/workflows/mobile-release.yml` | `assets/mobile-release.yml` | `env` values, runtime versions, the repository's own checks |
| `.github/workflows/mobile-promote.yml` | `assets/mobile-promote.yml` | `env` values, runtime versions |
| `.github/scripts/mobile-release.mjs` | `assets/mobile-release.mjs` | No |
| `<app>/mobile-release.json` | `assets/mobile-release.json` | Starting `version` only |
| `<app>/fingerprint.config.js` | `assets/fingerprint.config.js` | Merge with an existing file |
| `<app>/eas.json` | `assets/eas.json` | Merge with existing profiles |
| `<app>/app.config.ts` | `assets/app.config.ts` is an example | Merge into the app's own config |
| `docs/mobile-releases.md` | `assets/mobile-releases.md` | Adapt to the repository |

`<app>` is the folder with the app's `package.json`, the repository root in a
single-app repository.

Both workflows start with the same two settings:

- `APP_DIR`: `<app>` relative to the repository root. Default `.`.
- `TAG_PREFIX`: text before the version in Git tags. Default `v`. Use another prefix,
  such as `mobile-v`, when something else in the repository already uses `v*` tags.

The workflows install with pnpm and read its version from `packageManager` in the root
`package.json`. An existing app keeps its package manager. Change the setup and install
steps in both workflows to match.

## `mobile-release.json`

```json
{
  "version": "0.0.0",
  "runtimeVersion": { "android": "0", "ios": "0" }
}
```

This file carries the version and runtimes into the EAS build archive and the update
bundle. The workflow fills it in on the runner and never commits the result.

- The committed `version` is the starting point. Without an earlier release tag, the first
  release bumps it: `0.0.0` with `minor` gives `0.1.0`. An app already at `1.4.2` commits
  `1.4.2`. After that, Git tags hold the current version and this file stays as it is.
- Keep both committed runtimes at `"0"`. It marks local and manual builds, and the workflow
  ignores builds with that runtime when it looks for the last release build.
- Runtimes are strings that hold positive integers, one sequence per platform.

## App config

The config must be dynamic (`app.config.ts` or `app.config.js`) and:

- read `version` from `mobile-release.json`. Do not set `ios.version`, `android.version`,
  `ios.buildNumber` or `android.versionCode`.
- set `android.runtimeVersion` and `ios.runtimeVersion` from the same file. Do not set a
  top-level `runtimeVersion` or a runtime policy.
- choose the variant from `process.env.APP_VARIANT`, one of `development`, `preview` or
  `production`. Each variant has its own name, Android package and iOS bundle
  identifier, so all three can be installed side by side. Production keeps the app's existing
  identifiers. Use a separate `scheme` per variant too.
- fall back to `development` when `APP_VARIANT` is unset, and throw for an unknown value.
- set `updates.url` and `extra.eas.projectId` from the linked EAS project.
- keep the version, runtime, commit, date and other per-release values out of `extra` and
  config plugin options. They would change the native fingerprint on every release.

The app uses Continuous Native Generation: Git ignores `android/` and `ios/`. With
committed native folders, EAS takes versions and runtimes from them and ignores the app
config, so this setup does not work as shipped.

## `eas.json`

| Profile | Channel | EAS environment | `APP_VARIANT` | Android | iOS |
|---|---|---|---|---|---|
| `development` | none | `development` | `development` | APK with dev client | ad hoc with dev client |
| `preview` | `preview` | `preview` | `preview` | APK | ad hoc |
| `production` | `production` | `production` | `production` | APK | ad hoc |

All three use `distribution: internal`. `preview` and `production` use `autoIncrement`.
`cli.appVersionSource` is `remote`, so EAS manages `versionCode` and `buildNumber`. Do not
set `cli.requireCommit`, because the workflow builds with a modified `mobile-release.json`.

The profile, channel, environment and variant of a release always share one name. The script
relies on that. It sets `APP_VARIANT` itself for `eas update`, which does not read `eas.json`
`env`. Put other variables in the matching EAS environment, not in profile `env`, or updates
will miss them.

## App dependencies and UI

- `expo-updates`, `expo-constants` and `expo-dev-client` are installed at the versions
  `expo install` picks. The app uses Expo SDK 52 or newer, which includes `expo/fingerprint`.
- Some screen, such as Settings or About, shows `Constants.expoConfig?.version`. That value
  comes from the running update. Do not use `Application.nativeApplicationVersion`, which
  shows the version of the installed binary and stays behind after an update.

## Workflow inputs

**Mobile release** (`mobile-release.yml`), started by hand on `main`:

| Input | Values | Default |
|---|---|---|
| `bump` | `patch`, `minor`, `major` | `patch` |
| `delivery` | `auto`, `runtime` | `auto` |
| `channel` | `preview`, `production` | `preview` |
| `platform` | `android`, `ios`, `both` | `both` |

**Mobile promote to production** (`mobile-promote.yml`), started by hand on `main`:

| Input | Values | Default |
|---|---|---|
| `tag` | an existing preview release tag, such as `v1.4.0` | required |
| `delivery` | `auto`, `runtime` | `auto` |

Promotion covers the platforms in the preview release. It rebuilds or updates the
production variant from the tag's commit with the production environment.

## Credentials

The only repository secret is `EXPO_TOKEN`, an Expo access token. The built-in GitHub token
creates tags and releases, through `contents: write` in each workflow. Signing credentials
stay on EAS.
