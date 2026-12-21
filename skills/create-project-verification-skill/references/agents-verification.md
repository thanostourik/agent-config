## Verification

Before calling work on <app> complete, verify it with
[verify-<app>](.agents/skills/verify-<app>/SKILL.md). Run
`.agents/skills/verify-<app>/bin/verify up`. For a bug, drive the feature that shows it
before the fix, and see it fail. Update the recipes for behavior the change adds, alters
or removes. Drive only the changed behavior while working. Finish each drive
before editing or reviewing. Wait for every reviewer before editing or driving.
The outer caller owns one final regression after all reviews and simplification.
Inspect `verify affected --dry`, then run `verify affected` once with any extra
`--include <feature>` choices. Resolve failures and run `verify down` at the end. `verify affected` skips validated reference-only edits and drives changed recipes and the
features that check the code it edited. Run `verify all` only when asked. A refactor is
verified too, even though it is meant to change no behavior.

Never attach to or change services and data the verification did not create. Report each
driven feature as pass, fail or blocked, include proof for the feature of the change
(embedded `.png` screenshot for a UI, or a short verbatim response, output, or log excerpt
otherwise, with absolute paths checked after `verify down`), and report cleanup failures
separately.

Run the focused checks relevant to the change as well:

- Tests: `<command>`, or "none" when the repo has no test suite
- Lint and type checks: `<command>`, or "none"

`/verify-<app> full` drives every feature, repairs the failing ones and records what no recipe
covers. `/maintain-project-verification-skill` brings this skill up to date with its generator.
