# Mobile releases

We release the app from GitHub, and Expo hosts it. There are no automatic releases.

## Make a release

1. On GitHub, open **Actions > Mobile release > Run workflow** and keep the branch on `main`.
2. Choose the inputs and run it.

| Input | Meaning |
|---|---|
| `bump` | Which part of the version goes up |
| `delivery` | `auto` sends an update when the native app is unchanged and otherwise makes a build. `runtime` always makes a build |
| `channel` | `preview` for testing, `production` for everyone |
| `platform` | `android`, `ios` or `both` |

A finished run creates a Git tag and a GitHub Release with links to Expo.

## Promote to production

Test the preview release on a phone. Then open **Actions > Mobile promote to production**,
enter its tag, such as `v1.4.0`, and run it. Production gets the same source with the
production settings.

## Install

Open the **Build** link in the GitHub Release on your phone. Releases marked "Over-the-air
update" reach installed apps on their own, after the app is started twice. Releases marked
"New build" must be installed from the link. iPhones must be registered on Expo first.

## Versions

- The release, such as `1.4.0`, goes up every time.
- The runtime, such as `4`, goes up with each new build. Updates reach only apps with the
  same runtime.

Both are shown in the app. The release workflow fills in `mobile-release.json` while it runs,
so do not change that file for a release.

## When something goes wrong

- **A run failed:** nothing was released. Fix the cause and run the workflow again. Do not
  install a build that has no GitHub Release.
- **An update is bad:** in the app folder, run `npx eas-cli update:rollback <group ID>`. The
  ID is the last part of the Update link in the release. Then fix it on `main` and release
  again.
- **A build is needed although `auto` sends an update:** run Mobile release with
  `delivery: runtime`. This is needed after registering an iPhone or when a build expired.
