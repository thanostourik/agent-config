# Distribution

## One-time setup

The user does these steps, because they involve their accounts. Leave out what is done
already. `<app>` is the app folder, and `<eas>` is the `eas` command from
`mobile-release.config.json`, such as `pnpm dlx eas-cli@28.3.1`.

1. Sign in on the machine that releases: `gh auth login` for GitHub and `<eas> login` for Expo.
   Git must be able to push to `main`.
2. In `<app>`, run `<eas> init` to create or link the EAS project. Put the project ID in
   `updates.url` and `extra.eas.projectId`. EAS cannot write to a dynamic app config itself.
3. On expo.dev, open the project's environment variables. Add the app's variables to the
   `development`, `preview` and `production` environments. A variable that starts with
   `EXPO_PUBLIC_` ends up readable in the app, so it must not hold a secret.
4. For Android, check whether the app was ever installed from a build signed elsewhere. If
   so, upload that keystore for each release profile with
   `<eas> credentials:configure-build --platform android --profile <profile>`. Android
   rejects an upgrade signed with another key. A new app needs nothing here, because EAS
   creates its keystore during the first build.
5. For iOS, which needs a paid Apple Developer account, register each phone with
   `<eas> device:create`. Then run
   `<eas> credentials:configure-build --platform ios --profile <profile>` for each
   release profile, sign in to Apple and choose the phones. A release cannot do this,
   because it never asks questions.
6. In the Expo project settings, decide whether internal builds can be opened without signing
   in. Turn that off when the repository is public, because release notes link to the build page.
7. Only with the GitHub workflows: on expo.dev, create an access token. A robot user with the
   Developer role limits what it can do. In the GitHub repository, open Settings > Secrets and
   variables > Actions and add it as `EXPO_TOKEN`. GitHub shows the Run workflow button once
   the workflows are on `main`.

After the first Android build, back up the keystore from
`<eas> credentials --platform android`. Without it, no later build can replace the
installed app.

## Builds outside a release

For work on native code, build the development variant with
`<eas> build --profile development --platform android`. It has its own app and no channel, so
it cannot disturb a release.

Do not run `eas build` or `eas update` for the preview or production profile. Such a build
carries the last release's version and runtime although its code differs, so later updates
could break it. Use `mobile:release --delivery runtime` to force a build.

## Installing

Open the Build link in the GitHub Release and install from that page on the phone. The links
lead to Expo's build page. Direct download links stay out of release notes and logs.

- **Android** asks once for permission to install from the browser.
- **iOS** installs only on phones registered before the build. Turn on Developer Mode when iOS asks.

After that, updates arrive on their own. The app downloads an update when it starts and shows
it on the next start. A new build has to be installed by hand, so tell people when a release
says "New build".

## Adding an iPhone

Register it with `<eas> device:create`. For each release profile, run
`<eas> credentials:configure-build --platform ios --profile <profile>` and add the
phone. Then run `mobile:release --platform ios --delivery runtime`. Builds made earlier do not
install on the new phone.

## Rolling back

Rollback happens on Expo, not through the release script.

- **A bad update:** in `<app>`, run `<eas> update:rollback <group ID>`. The ID is the
  last part of the Update link in the release. Phones go back to the update before it, or to
  the version built into the app. Only the newest update of a runtime can be rolled back. For
  a release with updates on both platforms, do this for each Update link that has its own ID.
- **A bad build:** reinstall an earlier build from its release page. Android refuses to
  install an older build over a newer one, so the app has to be removed first, with its data.

Tags and releases stay as they are. Fix the problem on `main` and release a new version.

## Costs and limits

Check Expo's pricing page before promising anything, because the limits change. Builds and
updates count against the plan, and internal builds expire after a while. The workflows wait
for the build, so GitHub minutes count as well in a private repository.
