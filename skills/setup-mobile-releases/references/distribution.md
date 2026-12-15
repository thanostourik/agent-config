# Distribution

## One-time setup

The user does these steps, because they involve their accounts. Leave out what is done
already. `<app>` is the app folder.

1. Sign in with `npx eas-cli login`. In `<app>`, run `npx eas-cli init` to create or link the
   EAS project. Put the project ID in `updates.url` and `extra.eas.projectId`. EAS cannot
   write to a dynamic app config itself.
2. On expo.dev, open the project's environment variables. Add the app's variables to the
   `development`, `preview` and `production` environments. A variable that starts with
   `EXPO_PUBLIC_` ends up readable in the app, so it must not hold a secret.
3. For Android, check whether the app was ever installed from a build signed elsewhere. If
   so, upload that keystore for each release profile with
   `npx eas-cli credentials:configure-build --platform android --profile <profile>`. Android
   rejects an upgrade signed with another key. A new app needs nothing here, because EAS
   creates its keystore during the first build.
4. For iOS, which needs a paid Apple Developer account, register each phone with
   `npx eas-cli device:create`. Then run
   `npx eas-cli credentials:configure-build --platform ios --profile <profile>` for each
   release profile, sign in to Apple and choose the phones. The workflow cannot do this,
   because it has no Apple sign-in.
5. On expo.dev, create an access token. A robot user with the Developer role limits what the
   token can do. In the GitHub repository, open Settings > Secrets and variables > Actions and
   add it as `EXPO_TOKEN`.
6. In the Expo project settings, decide whether internal builds can be opened without signing
   in. Turn that off when the repository is public, because release notes link to the build page.
7. Merge the workflows to `main`. GitHub shows the Run workflow button only then.

After the first Android build, back up the keystore from
`npx eas-cli credentials --platform android`. Without it, no later build can replace the
installed app.

## Installing

Open the Build link in the GitHub Release and install from that page on the phone. The links
lead to Expo's build page. Direct download links stay out of release notes and logs.

- **Android** asks once for permission to install from the browser.
- **iOS** installs only on phones registered before the build. Turn on Developer Mode when iOS asks.

After that, updates arrive on their own. The app downloads an update when it starts and shows
it on the next start. A new build has to be installed by hand, so tell people when a release
says "New build".

## Adding an iPhone

Register it with `npx eas-cli device:create`. For each release profile, run
`npx eas-cli credentials:configure-build --platform ios --profile <profile>` and add the
phone. Then start Mobile release for iOS with `delivery: runtime`. Builds made earlier do
not install on the new phone.

## Rolling back

Rollback happens on Expo, not through these workflows.

- **A bad update:** in `<app>`, run `npx eas-cli update:rollback <group ID>`. The ID is the
  last part of the Update link in the release. Phones go back to the update before it, or to
  the version built into the app. Only the newest update of a runtime can be rolled back. For
  a release with updates on both platforms, do this for each Update link that has its own ID.
- **A bad build:** reinstall an earlier build from its release page. Android refuses to
  install an older build over a newer one, so the app has to be removed first, with its data.

Tags and releases stay as they are. Fix the problem on `main` and release a new version.

## Costs and limits

Check Expo's pricing page before promising anything, because the limits change. Builds and
updates count against the plan, and internal builds expire after a while. The workflow waits
for the build, so GitHub minutes count as well in a private repository.
