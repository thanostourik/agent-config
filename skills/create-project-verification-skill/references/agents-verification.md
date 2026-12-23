## Verification

For a new change to <app>, run `.agents/skills/verify-<app>/bin/verify begin`
on the working branch before the first edit. Skip this when verifying work
already underway. Follow [verify-<app>](.agents/skills/verify-<app>/SKILL.md).
Run `verify up` before driving features. For a bug, drive the feature that shows it
before the fix, and see it fail. Update the recipes for behavior the change adds, alters
or removes. Drive only the changed behavior while working. Finish each drive
before editing or reviewing. Wait for every reviewer before editing or driving.
The outer caller owns one final regression after all reviews and simplification.
Inspect `verify affected --dry`, then run `verify affected` once with any extra
`--include <feature>` choices. Resolve failures and run `verify down` at the end.
`verify affected` selects changed recipes and checks of edited code since
`begin`, or across the branch without a start. It skips validated reference
corrections. Verify refactors too. Run `verify all` only when asked.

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
