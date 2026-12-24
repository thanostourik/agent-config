## Verification

Before calling work on <app> complete, verify it with
[verify-<app>](.agents/skills/verify-<app>/SKILL.md), as its "Check a change" section says.
Size the check to what could go wrong: no drive for a change nobody can notice, one
`verify look` for one that only alters how something looks or reads, a recipe up to the step
that matters for one result, and whole recipes for changed behavior.

For a bug, drive the feature that shows it before the fix, and see it fail. Update the
recipes for behavior the change adds, alters or removes. An edited recipe need not be run.
Drive only the changed behavior while working. Finish each drive before editing or reviewing.
Wait for every reviewer before editing or driving. After all reviews, the outer caller runs
`.agents/skills/verify-<app>/bin/verify affected` once, which lists recipes near the change
and drives nothing. It then drives only those with a result the change could alter, resolves
failures and runs `verify down`. Run `verify all` only when asked.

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
