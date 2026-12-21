# One review cycle and one fast regression run

Run focused checks while developing. Review, edit and verify in separate
phases. Run the remaining regression checks once on the final code. Make
that run fast even with an empty cache.

The baseline was six broad runs totaling 6 h 10 m 37 s. The last took
63 m 10 s for 18 recipes on one emulator. Three network setup recipes took
25 m 18 s. The 303 Maestro calls included app interactions and waits. The
logs do not say how much of that time was startup.

**Proposed performance goals** on the same warm emulator with no cached
passes are under one minute for a label change and under ten minutes for
the representative multi-screen change. Measure the complete task as well,
including focused checks and any extra named runs. These are benchmarks.
Never stop early, drop assertions or mark missing proof as a pass to meet
them.

## 1. Give the outer workflow ownership of verification

Change `tourik`, `peer-review-loop`, `peer-review` and their callers together.
Today Tourik requests verification before review and each loop requests
final verification. Replace those overlapping instructions with this order.

1. Reproduce a bug with the smallest relevant check. Wait for it to finish.
   Edit, finish editing, then run focused checks. Commit the working change.
2. Review one recorded commit. Only independent reviewers can overlap.
   Reviewers inspect code and existing evidence. They send proposed checks
   to the caller. Wait for every reviewer, including replacements.
3. Reproduce accepted findings as needed, finish those checks, apply the
   fixes together, then run only the focused checks for the changed
   behaviors. Commit before starting another round.
4. In Tourik, after two rounds with fixes, move the read-only `depatch`
   analysis ahead of the next review. Run it once. Apply accepted
   simplifications, check them and include them in the next review.
5. Freeze the final candidate. Inspect `verify affected --dry`, resolve
   coverage questions, then run the remaining regression checks once.
   Collect evidence, finish verification and only then review the evidence.
   Clean up even on failure.

Keep one round count in the existing review ledger for the entire task.
Use the configured limits (three rounds, five for a qualifying issue) or the
user's explicit choice. Resuming, changing reviewers and simplifying code
never reset the count. At the limit, disclose unreviewed fixes. Skip
optional edits that would require another review.

A standalone review loop owns its own finish. Under Tourik or `takeover`,
the caller owns it. Preserve takeover's explicit comparison against the
author's version. Keep standalone verification, full-suite maintenance and
companion checkouts working.

## 2. Make conflicting operations fail before they start

At task start the outer caller opens or resumes a record in the worktree's
ignored scratch directory beside the review ledger. Keep it across commits
and environment restarts. Store the phase, source snapshot, active reviewers
and final result. Record each round once when the caller opens it. Render
the count in the ledger. Close the task after cleanup.

Use one small helper for atomic phase changes. Ship the same source with
the generated runner and the installed review command. Both must consult
the app worktree's record, including in companion mode. Standalone commands
still work without Tourik installed.

- Have `bin/peer-review` refuse to start during a drive, register each
  reviewer before launch and release it on exit. Delegated reviews stay
  active through `--check`. The caller registers read-only analysis and
  closes the round after all reports.
- Have the generated `bin/verify` reject live work outside verification
  phases. Allow named checks during focused verification. Only the outer
  caller advances to final verification after recording the review outcome.
  Reject early broad runs. A duplicate request returns the recorded result
  for the same inputs. Dry runs never consume the final run.
- Require the agent to wait for completion before editing. Block edits
  through tool hooks where supported. Compare source content and HEAD at
  the start and end of review and verification. A shell lock cannot prevent
  every editor from writing. Discard invalid proof on drift and preserve
  the edits. Never publish a cache hit from an interrupted run.
- On interruption, reconcile recorded jobs before resuming. Never clear a
  live owner's lock. After a real failure, finish the drive, repair the
  problem, check the fix and resume only failed, unfinished, newly selected
  or invalidated checks. Recompute selection after a rebase or later edit.
  Report why each check ran again.

Exercise both launch orders, simultaneous reviewers, an early final run,
a duplicate invocation, a mid-run edit and an interrupted delegate. The
rejected commands must do no work. A resumed task must keep its round count.

## 3. Select behaviors before driving the app

Change `select_affected` in the generator's `references/verify` together
with `references/reach`. Use the same selection for dry and live runs.
Print the reason, prior timing when known and reuse decision for each
recipe. Let the caller include relevant named checks in the final selection
so the runner can remove duplicates.

- Map edited source ranges to the functions cited by each expectation.
  Select the recipes that assert the changed result. Show navigation-only
  callers separately. Use word overlap to rank uncertain matches. The
  current five-result cutoff must never hide a directly changed behavior.
- Split long recipes at observable outcomes using the existing feature
  scripts and `# expects` references. Separate form display, successful
  submission, rejection, cancellation, timeout and recovery. Each must
  run independently. Keep the complete set available to `verify all`.
- Move repeated navigation and selectors into shared setup helpers.
  A label change should update one helper and exercise its affected route
  and visible assertion once. A change to timeout logic must select the
  relevant timeout cases. A shared behavior change must reach every
  distinct outcome it affects. Keep uncertain matches visible for review.
- Keep expensive setup out of unrelated scenarios. Use existing isolated
  fixtures to reach the starting state directly. Keep a real end-to-end
  path for the setup itself. Check that splitting does not multiply login
  and navigation costs.

## 4. Reuse proof safely and fix coverage reporting

Replace the whole-checkout comparison in `state_of` only where dependencies
are known. Include the recipe, helpers, fixtures, relevant app sources,
shared runtime inputs and driver version. Include companion sources and
uncommitted changes. Treat `# touches` and the call search as hints until
the dependency set is demonstrated complete. Fall back to the existing
conservative check for unknown inputs. Keep the original proof and its
source revision. Missing proof forces a rerun.

Compare uncovered actions and entry points at the merge base and candidate
using the same extraction rules and each revision's coverage. Today any
uncovered action in an edited file can fail the command. Report unchanged
inherited gaps separately. Fail for a new gap, lost coverage or a changed
uncovered handler even when its label is unchanged. Flag uncertain matches
for inspection before driving. A coverage-only failure should rerun the
analysis without repeating passing UI checks.

Demonstrate an unrelated edit reusing a pass, a shared dependency edit
invalidating all consumers, and an ambiguous edit falling back safely.
Exercise an inherited gap, a new action, a changed handler and a removed
assertion against the same base.

## 5. Reduce the cost of each Android check

Start with the three longest network flows and the expiry check. Change
`references/maestro.sh`, the runner's `profile` output, recorder guidance
and the maintenance instructions for project recipes.

1. Add Maestro calls and durations to the existing profile. Separate queue
   time, setup, driver startup, interaction, intentional waits and cleanup
   where measurable. Keep unknown time explicit. Measure a minimal flow
   before attributing savings to startup.
2. Combine adjacent UI operations in one Maestro invocation until a fixture
   change, backend check or isolation boundary requires returning to the
   shell. Preserve screenshots and failure locations. Reuse an authenticated
   session only for the same actor when login is outside the behavior.
3. Replace sleeps with observable completion. Use existing simulator controls
   or run-local timer settings. For expiry, seed a nearly expired reading
   when the app uses that timestamp. Prove the state both before and after
   the boundary. If the app owns the clock, retain the real wait in its
   dedicated case until a controllable clock is approved. Keep production
   defaults, persistence checks and cancellation semantics intact.

Measure each changed flow at least twice before and after on the same warm
stack. Compare median active time, call counts, failure behavior and saved
proof. Keep the emulator count and concurrency unchanged.

## 6. Ship and prove the whole workflow

1. Capture the original selection, profiles and expected outcomes before
   editing. Use saved runs where available. Implement the ordering and
   guards first, then selection, coverage, reuse and driver changes.
2. Update the generated `agents-verification.md` and `verify-skill.md`,
   creation and maintenance skills, `copy-files`, `upgrade` and the
   verification guide. Ship the same rules for new and existing projects.
   An upgrade must retain project helpers and flag long recipes for
   deliberate splitting. Copying a runner cannot rewrite those flows.
3. Run the existing suite with `python -m unittest discover -s tests -v`.
   Apply and check sync in a temporary home. Inspect the installed tools.
   Exercise fresh generation, a repeated upgrade, a companion checkout
   and a non-Android project. Confirm cleanup and unchanged full-suite
   behavior.
4. Deliver the rollout through `maintain-project-verification-skill`.
   Keep implementation here. Exercise the generated commands in disposable
   checkouts. When maintenance is invoked in a project, migrate its recipes
   there. For mobile changes replay a label edit, a timer edit and a
   representative multi-screen change. Compare expected
   outcomes, selected and skipped cases, screenshots, driver calls and
   elapsed time against the baseline. Include setup and queue time
   separately. Run the final multi-screen comparison with an empty pass
   cache so reuse cannot hide a slow first run.
5. Check the task timeline for zero overlap between editing, review and
   verification, one final regression and no repeated unchanged passes.
   Publish the before and after measurements and remaining slow steps.
   If a goal is missed, use the profile to identify the next change.
   Report project runtime gains only after measuring them during maintenance.
