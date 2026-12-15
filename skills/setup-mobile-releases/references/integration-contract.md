# Integration contract

What an Expo app must provide so the shipped release script works. New apps use the names on
this page. Existing apps keep their own profile names, variant variable, app identifiers,
package manager and history, as described in each section.

`<app>` is the folder with the app's `package.json`, the repository root in a single-app
repository.

## Files

| Path | From | Change it? |
|---|---|---|
| `<app>/scripts/mobile-release.mjs` | `assets/mobile-release.mjs` | No |
| `<app>/mobile-release.config.json` | `assets/mobile-release.config.json` | Yes, the app's settings |
| `<app>/mobile-release.json` | `assets/mobile-release.json` | Starting version and runtimes only |
| `<app>/fingerprint.config.js` | `assets/fingerprint.config.js` | Merge with an existing file |
| `<app>/eas.json` | `assets/eas.json` | Merge with existing profiles |
| `<app>/app.config.ts` | `assets/app.config.ts` is an example | Merge into the app's own config |
| `docs/mobile-releases.md` | `assets/mobile-releases.md` | Adapt to the repository |
| `.github/workflows/mobile-release.yml`, `mobile-promote.yml` | `assets/` | Optional, see [Workflows](#workflows) |

The script finds the app from its own location, so the current folder and the project name do
not matter. Add both commands to the app's `package.json`:

```json
"mobile:release": "node scripts/mobile-release.mjs release",
"mobile:promote": "node scripts/mobile-release.mjs promote"
```

In a monorepo, also add them to the root `package.json` with the path to the script, so that
people can run them from the root.

## Commands

```sh
pnpm mobile:release [--bump patch|minor|major] [--delivery auto|runtime] [--channel preview|production] [--platform android|ios|both]
pnpm mobile:promote <tag> [--delivery auto|runtime]
```

The defaults are `patch`, `auto`, `preview` and `android`. With npm, put `--` before the
options, as in `npm run mobile:release -- --bump minor`. Otherwise npm keeps them for
itself, and the script refuses to run.

## `mobile-release.config.json`

| Setting | Meaning | Default |
|---|---|---|
| `tagPrefix` | Text before the version in Git tags. Use another, such as `mobile-v`, when something else in the repository uses `v*` tags | `v` |
| `profiles` | Names of the preview and production profiles in `eas.json` | `preview`, `production` |
| `versionFiles` | JSON files that also carry the version, relative to `<app>` | `["package.json"]` |
| `install` | Command that installs exactly the locked dependencies. Runs at the repository root | `pnpm install --frozen-lockfile` |
| `eas` | Command that runs the pinned EAS CLI | `pnpm dlx eas-cli@28.3.1` |

- An npm app uses `npm ci` and `npx --yes eas-cli@28.3.1`, and adds `package-lock.json` to
  `versionFiles`. `npx` fails in a project whose `devEngines` requires pnpm.
- List every file that should show the release. When only the root `package.json` of a monorepo
  has a version, use `["../../package.json"]`. A listed file without a version is an error.
- Keep the EAS CLI pinned. A global `eas` can be any version. When you raise the pin, check
  `eas build`, `build:list`, `build:view`, `update`, `update:list`, `config` and
  `fingerprint:generate` for changed options or JSON output.

## `mobile-release.json`

```json
{
  "version": "0.0.0",
  "runtimeVersion": {
    "android": "0",
    "ios": "0"
  }
}
```

The script fills this file in and commits it to `main` with every release.

- `version` starts as the app's current version, the same in every version file. The first
  release bumps it. `0.0.0` with `--bump minor` gives `0.1.0`.
- Runtimes are strings that hold whole numbers, one per platform. A new app starts at `"0"`.
  An app that already counts runtimes starts with the last one it used on each platform, and
  the next native build gets the number after it.
- Do not add a `release` key by hand. The script adds it, and it marks a release that the
  script started. Without it, the version is only a starting point.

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

Every release changes the version files, so the fingerprint must not depend on them. The
app's own `package.json` is fine, because the fingerprint does not read its version. A
`package.json` in another folder, such as the repository root, counts as a whole on SDK 57
when the app config or a plugin reads it. Then every release would become a build. Do not
read it there. Adding it to `ignorePaths` is no fix, because that also hides edits that
matter to the native app.

## App config

The config must be dynamic (`app.config.ts` or `app.config.js`) and:

- read `version` only from `mobile-release.json`, not from `package.json`. Do not set
  `ios.version`, `android.version`, `ios.buildNumber` or `android.versionCode`.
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
set `cli.requireCommit`, because a promotion sets the production runtime in its temporary copy.

Both release profiles need a `channel` and an `environment`. The script reads them and the
profile's `env` with `eas config` and uses them for the fingerprint, the build and the update.

## Environment variables

A release must give the same result on every machine. The EAS commands therefore get only
basic system variables, `EXPO_TOKEN` and the profile's `env`. Shell variables and `.env`
files are ignored.

- Put each variable the app needs in one place, either profile `env` or the EAS environment.
  When both set it, builds use the first and updates the second.
- A file that Git ignores, such as `google-services.json`, exists only on some machines. Add it
  to the EAS environment as a file variable and read its path in the app config.

## App dependencies and UI

- `expo-updates`, `expo-constants` and `expo-dev-client` are installed at the versions
  `expo install` picks. The app uses Expo SDK 52 or newer, which includes `expo/fingerprint`.
- The release script needs Node.js 22 or newer, and the lockfile has to be up to date.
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

## README and agent instructions

Adapt both texts to the package manager and to what the repository already says. Put the
first in the README:

````markdown
## Mobile releases

Releases run from your machine, on an up-to-date `main`:

```sh
pnpm mobile:release                                      # patch release to preview, Android
pnpm mobile:release --bump minor --platform both
pnpm mobile:release --delivery runtime                   # force a new build
pnpm mobile:promote v1.5.0                               # tested preview release to production
```

Sign in first with `gh auth login` and `pnpm dlx eas-cli@28.3.1 login`. See
[mobile releases](docs/mobile-releases.md) for installing, retries and rollback.
````

Put the second in the repository's `AGENTS.md`, or the file it uses for agents:

```markdown
## Mobile releases

- Release only when asked, with `pnpm mobile:release` or `pnpm mobile:promote <tag>`. Both
  publish to real phones, and a release pushes a commit to `main`.
- Never run `eas build` or `eas update` for the preview or production profile yourself, and
  never edit `mobile-release.json` or create version tags by hand.
- After a failed run, run the same command again. Read docs/mobile-releases.md before doing
  anything else.
```

## Existing workflows

A local release does not need GitHub Actions, but it can start them. It pushes a commit to
`main` and creates a tag and a GitHub Release, under the user's own account. Read the
repository's workflows before setup and look for these triggers:

| Trigger | Started by |
|---|---|
| `push` to `main` | The version commit of every release |
| `push` of tags, `create` | The tag of every release |
| `release` | Every new GitHub Release. A promotion edits one, which also counts |

- Checks that run again on the version commit are harmless. The release does not wait for them.
- A workflow that deploys or publishes something else on `v*` tags or on releases would run
  for every mobile release. Choose another `tagPrefix`, such as `mobile-v`. A `release`
  trigger has no tag filter, so tell the user and let them decide.
- Tell the user which workflows a release starts. In a private repository they use Actions
  minutes, so never promise that local releases use none.
- Do not disable or change existing workflows, and do not add `[skip ci]` to the version commit.

The release lock is neither a branch nor a tag, so it starts nothing. Releases made by the
optional workflows below start no `push` or `release` workflows, because GitHub ignores events
from its built-in token.

## Workflows

The two workflows let people start the same commands from GitHub. Nothing depends on them, so
leave them out or delete them when nobody needs that.

- Set `working-directory` of the last step to `<app>`, and match the Node version and the
  package manager setup to the repository.
- Add one repository secret, `EXPO_TOKEN`. The built-in GitHub token commits, tags and creates
  releases through `contents: write`.
- Keep the install step separate. It runs the dependencies' install scripts, which must not
  see the tokens.
- If a rule protects `main`, the built-in token cannot push the version commit and the run
  stops before EAS. Release from a machine whose account may push instead.
