# Versioning

## Three numbers

| Number | Example | Changes | Who sets it |
|---|---|---|---|
| Release | `1.4.0` | On every release, updates included | The `bump` input |
| Runtime | `4` | With every new native build, per platform | The release script |
| Build number | `57` | With every build | EAS |

The release is what people see and what the Git tag holds. The runtime says which updates
an installed app can run. An update reaches only the apps with the same runtime.

Preview and production share one runtime sequence per platform. A promoted build normally
keeps the runtime that was tested in preview.

## Build or update

With `delivery: auto`, the script compares the app's native fingerprint with the one of the
last released build on the same channel and platform.

| Situation | Result |
|---|---|
| No released build yet | Build with a new runtime |
| Fingerprint changed | Build with a new runtime |
| Fingerprint unchanged | Update on the same runtime |
| `delivery: runtime` | Build with a new runtime |
| Promotion, and the tag's runtime is newer than production's | Production build with the tag's runtime |

Use `delivery: runtime` when a build is needed although the fingerprint cannot show it:

- a build setting in `eas.json` changed, such as the build image
- a new iPhone was registered and needs an ad hoc build that includes it
- the last build expired on Expo, so nobody can install it any more

When a forced build hides a native change from the fingerprint, force it on each channel that
gets the change. Promotion does this by itself, because the tag's runtime is newer.

## Where the state lives

- Git tags hold the current version.
- Each GitHub Release holds its channel, delivery, runtime, fingerprint and Expo links, in a
  hidden comment above the table. Editing the rest of the notes is safe. Without that comment,
  the next release builds instead of updating.
- EAS holds the builds. The script looks there only to avoid using a runtime twice.

Nothing is committed to `main`.

## After a failure

The tag and the release are created last, after every build and update succeeded. If a run
fails, fix the cause and start it again.

- **One of two builds failed.** The finished build stays on Expo but is not a release. Nobody
  should install it, because it gets no updates. The next run compares with the last released
  build and skips the runtime that was used.
- **The update went out but GitHub failed.** Phones already have it. The next run publishes
  the same version number again and records it.
- **A run was started again on an older commit.** The script refuses when the latest tag is
  not part of that commit's history. Start a new run from `main`.
- **A promotion failed.** The tag stays a preview release and can be promoted again.

A tag is promoted once, and production never goes back to an older tag. To undo a bad
version, roll back on Expo or release a new one.
