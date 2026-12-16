# Make verification cheaper to maintain

A developer should be able to clone a project and run its verification skill with
the project's own tools. Keep the runner and recipes in each repository. Change
how we upgrade them and what makes a recipe need repair.

## 1. Upgrade several projects with one request

Keep `/maintain-project-verification-skill` for the current project. Add
`/maintain-project-verification-skill all` to the same skill. It works outside a
Git checkout and gives one report with a result and PR link, when applicable,
for each repository.

- Search local project folders for Git repositories that own
  `.agents/skills/verify-*/SKILL.md`. Use the host's local project list when
  available. Honor explicit search folders. If the host has no project list,
  search from the folder where the user ran the command. Report the search scope.
- Group worktrees by their Git repository and duplicate clones by remote. Count
  a companion QA repository once, even when it verifies several apps. Process
  multiple verification skills in the same repository together. Check for an
  upgrade already in progress and link to it instead of launching another.
- Give each repository to one agent running the existing upgrade procedure in
  an isolated checkout. Respect its branch, verification and PR rules. Preserve
  local work. Limit concurrent upgrades and serialize use of a shared device or
  service. If delegation is unavailable, process repositories in sequence.
- Continue past blocked projects. Report what changed, which projects were
  already current, and what blocked the rest. Open at most one PR per changed
  repository. A second run should produce no duplicate work or PRs.

## 2. Decide whether the app needs to start

Maintenance already runs only the features an upgrade can break. It still calls
`verify up` twice before finding out whether any feature needs to run.

Keep the four existing project checks for the stack, helpers, companion paths
and local configuration. After applying any repairs, run `verify lint`,
`verify affected --dry --base <before-upgrade>` and the coverage checks that
can run from source. Include helper callers and the existing runner smoke checks
when deciding what needs a live app.

| What changed | What maintenance does |
| --- | --- |
| Reporting instructions only | Finish with static checks when discovery is complete. |
| Only a source reference in a recipe | Validate the reference and coverage as described below. |
| Recipe steps or a shared helper | Start the app and exercise the changed recipe or representative callers. |
| Runner or environment scripts | Keep the existing smoke checks. For startup or reuse changes, run `up` twice and prove reuse. |

Start the app when discovery needs it, a repair requires it, or the impact is
unclear. A failed check is never evidence that nothing needs running. Clean up
only environments started for this upgrade. Keep full-suite runs out of maintenance.

## 3. Let tests teach the recipe what to check

A unit test might tell us that a blank title must be rejected. Use it to discover
that rule. The saved recipe should point to the application code responsible for
the rejection, so deleting the test leaves the recipe intact.

```text
# expects: a blank title is rejected (Editor.tsx: saveNote) -> Save without a title
```

- During creation and full verification, keep reading tests and documentation.
  Have the planner map each discovered case to a behavior and the recipe step
  that checks it, or record why it cannot be exercised. Keep the original test
  name or document heading in the temporary planning files only. Rebuild the
  mapping when those inputs change. A fresh clone can select and run features
  using the committed recipes alone.
- Update the recorder instructions, `brief`, `verify lint` and `verify uncovered`
  together. Today the last two look for the original source text in recipes.
  Compare the planned behaviors with the recorded ones instead. Two behaviors
  in one function still need two checks. Report an unmatched case as uncovered.
- Use real application functions for change selection in `reach`. For an inline
  handler, use the enclosing named component and keep the user action in the
  behavior description. Never invent a function to satisfy a coverage check.
- Have `verify affected` flag references broken by this change, including the
  old paths of renamed or deleted files. Show the recipe and missing name while
  the developer still has the change in front of them.
- Teach `verify affected` to skip a recipe edit only when the diff changes
  solely the source references in `# expects:` or paths in `# touches:`, the new
  references resolve and coverage is preserved. A production edit can still
  select that recipe independently. Changes to behavior, step labels, commands,
  prerequisites or scheduling still count. When unsure, run the recipe.

## 4. Share repeated interactions

When generating or repairing recipes, put repeated navigation, sign-in,
readiness checks and temporary directory setup in project helpers. If several
recipes open the same menu, put the selector and wait in one helper. Wait for
the menu to be usable. Keep each feature's business assertions in its recipe.
Exercise a changed helper through representative callers, including a cold start.
Leave unrelated recipes alone.

## 5. Recognize only the known bug

Today any failure in a marked step can be excused. If the known bug saves a date
one day early, a broken Save button must still fail.

Put the known assertion last. Give that specific failure a stable identifier
emitted only when the observed result matches the known defect. Have the runner
match both the step and identifier during the ordinary run. Avoid matching
variable log text. Fail normally on other errors. Flag an unexpected pass for
review without removing the marker or scheduling a rerun. Keep one blocking
defect per recipe so later checks remain reachable.

## Delivery and existing projects

Implement the selection and startup changes first. Then update generation,
repair and reporting. Exercise one upgraded project before enabling batch use.
Document both commands and the new behavior in the verification guide and skill
catalogue.

Have `upgrade` list existing test and documentation references for conversion.
Preserve the behavior and step, verify the production reference, and flag
ambiguous cases for review. Keep legacy selection working until those references
are replaced. For old step-only failure markers, require evidence of the exact
defect before granting an exemption. Review them as their recipes run. Avoid a
special run to rediscover old bugs.

## How to verify the changes

Use disposable checkouts and a temporary install home.

1. Upgrade two repositories, a duplicate checkout and a companion covering two
   apps. Include a blocked project. Check the combined report, preserved local
   edits and a second run with no duplicate PRs.
2. Count launches for a reporting edit, a reference correction, a helper edit
   and a startup change. Expect zero for the first two, a representative run
   for the helper and proof of reuse for the startup change.
3. Remove a unit test and rename a document heading. Neither should require a
   recipe edit. Edit the production function and confirm its recipe is selected.
   Rename it and confirm the stale reference is reported. Omit one of two cases
   for the same function and confirm coverage reports the gap.
4. Change a menu selector once in a helper and exercise two callers. Run a marked
   recipe with the known result, an unrelated error and a pass. Confirm three
   distinct reports without extra executions.
5. Run the existing Python suite and the repository's temporary-home sync
   procedure. Expect `No changes needed.` after installation. Inspect installed
   files, executable bits and tool exclusions.
