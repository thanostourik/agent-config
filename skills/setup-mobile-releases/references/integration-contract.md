# Integration contract

What an Expo app must provide so the shipped workflows and script work. New apps use the
names on this page. Existing apps keep their own profile names, version source, variant
variable and app identifiers, as described in each section.

## Files in the app's repository

| Path | From | Change it? |
|---|---|---|
| `.github/workflows/mobile-release.yml` | `assets/mobile-release.yml` | `env` values, runtime versions, the repository's own checks |
| `.github/workflows/mobile-promote.yml` | `assets/mobile-promote.yml` | `env` values, runtime versions |
| `.github/scripts/mobile-release.mjs` | `assets/mobile-release.mjs` | No |
| `<app>/mobile-release.json` | `assets/mobile-release.json` | Starting version and runtimes only |
| `<app>/fingerprint.config.js` | `assets/fingerprint.config.js` | Merge with an existing file |
| `<app>/eas.json` | `assets/eas.json` | Merge with existing profiles |
| `<app>/app.config.ts` | `assets/app.config.ts` is an example | Merge into the app's own config |
| `docs/mobile-releases.md` | `assets/mobile-releases.md` | Adapt to the repository |

`<app>` is the folder with the app's `package.json`, the repository root in a
single-app repository.

Both workflows start with the same four settings:

- `APP_DIR`: `<app>` relative to the repository root. Default `.`.
- `TAG_PREFIX`: text before the version in Git tags. Default `v`. Use another prefix,
  such as `mobile-v`, when something else in the repository already uses `v*` tags.
- `PREVIEW_PROFILE` and `PRODUCTION_PROFILE`: names of the two build profiles in
  `eas.json`. Defaults `preview` and `production`.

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

- A release bumps the highest release tag or the app config's version, whichever is higher.
  `0.0.0` with `minor` gives `0.1.0`. An app already at `1.4.2` starts with `1.4.2` here.
  Leave the file alone after that. The tags move on without it.
- To keep another version source, such as `package.json`, leave `version` out of the
  committed file and use `release.version ?? <that source>` in the app config.
  In TypeScript, type the imported file with an optional `version`, because the
  committed JSON has no `version` to infer.
- Runtimes are strings that hold whole numbers, one sequence per platform. A new app keeps
  both at `"0"`. An app that already counts runtimes commits the last one it used on each
  platform. The next native build then gets the number after it.

## `fingerprint.config.js`

`ignorePaths` keeps `mobile-release.json` out of the fingerprint, and `sourceSkips` keeps out
the version and runtime. Which skips exist depends on the Expo SDK. List the ones the app
has, from `<app>`:

```sh
node -p "Object.keys(require('expo/fingerprint').SourceSkips).filter(isNaN).join('\n')"
```

The fingerprint tool ignores names it does not know, so the shipped list can stay as it is.
The app needs `ExpoConfigVersions` and `ExpoConfigRuntimeVersionIfString`. SDK 57 has no
`EasJson`, `Easignore` or `AutolinkingConfigPaths`. There, any edit to `eas.json` or
`.easignore` leads to a new build, which is safe. Upgrading the SDK also changes the
fingerprint.

When `package.json` holds the version, do not add it to `ignorePaths`. The app's own
`package.json` needs no entry, because the fingerprint does not read its version. A
`package.json` in another folder, such as the repository root, counts as a whole on SDK 57
when the app config reads it. Ignoring it would also hide edits that matter to the native
app. Instead, leave its version alone between releases, or move the version to
`mobile-release.json`.

## App config

The config must be dynamic (`app.config.ts` or `app.config.js`) and:

- read `version` from `mobile-release.json`. Do not set `ios.version`, `android.version`,
  `ios.buildNumber` or `android.versionCode`.
- set `android.runtimeVersion` and `ios.runtimeVersion` from the same file. Do not set a
  top-level `runtimeVersion` or a runtime policy.
- choose the variant from an environment variable that each build profile sets in `env`. New
  apps use `APP_VARIANT` with `development`, `preview` or `production`. Each variant has its
  own name, Android package, iOS bundle identifier and `scheme`, so all three can be
  installed side by side. An existing app keeps its variable and its identifiers, because a
  changed identifier makes a different app on the phone. Preview and production may share
  one identifier, for example when sign-in or push notifications are registered to it. A
  phone then holds only one of them.
- fall back to the development variant when the variable is unset, and throw for an unknown value.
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

The release script reads the channel, environment and `env` of the selected profile with
`eas config`. It uses them for the fingerprint, the build and the update, so all three see
the same values. Both release profiles need a `channel` and an `environment`. Set each
variable in only one place, either profile `env` or the EAS environment. Builds prefer the
first and updates prefer the second.

## App dependencies and UI

- `expo-updates`, `expo-constants` and `expo-dev-client` are installed at the versions
  `expo install` picks. The app uses Expo SDK 52 or newer, which includes `expo/fingerprint`.
- Some screen, such as Settings or About, shows the release and the runtime:

  ```tsx
  import Constants from 'expo-constants';
  import * as Updates from 'expo-updates';

  const version = Constants.expoConfig?.version ?? 'unknown';
  const runtime = Updates.runtimeVersion ?? 'development';
  ```

  `Constants.expoConfig` comes from the running update. Do not use
  `Application.nativeApplicationVersion` for the release, because it shows the version of
  the installed binary and stays behind after an update.

## Workflow inputs

**Mobile release** (`mobile-release.yml`), started by hand on `main`:

| Input | Values | Default |
|---|---|---|
| `bump` | `patch`, `minor`, `major` | `patch` |
| `delivery` | `auto`, `runtime` | `auto` |
| `channel` | `preview`, `production` | `preview` |
| `platform` | `android`, `ios`, `both` | `android` |

**Mobile promote to production** (`mobile-promote.yml`), started by hand on `main`:

| Input | Values | Default |
|---|---|---|
| `tag` | an existing preview release tag, such as `v1.4.0` | required |
| `delivery` | `auto`, `runtime` | `auto` |

Promotion covers the platforms in the preview release. It rebuilds or updates the
production variant from the tag's commit with the production environment. Before it installs
anything from the tag, it checks on `main` that the tag is a preview release on `main`, is
not in production yet and is not older than what production has.

## Credentials

The only repository secret is `EXPO_TOKEN`, an Expo access token. The built-in GitHub token
creates tags and releases, through `contents: write` in each workflow. Signing credentials
stay on EAS.
