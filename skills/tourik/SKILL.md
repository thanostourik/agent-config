---
name: tourik
description: Use when the user asks for "tourik mode".
---

# tourik

Run only when the user asks for tourik mode. It means: "I'm not watching. Own
the work until the PR is ready for me to merge. Never merge it."

## What this mode allows

On top of the active instructions, you may rebase your own branch onto its
base and apply the simplifications in step 4 without asking again.

## Stay active

Keep working through step 6 without waiting for another prompt. When waiting
for PR checks, end the turn only if the harness has registered a watch that
will resume the work automatically.

## Steps

Run the `tourik` executable beside this skill from the project checkout.
It only inspects the project and reports decisions for you to act on.

1. **Intent.** Find what the change must do:
   - When the user gives a Jira ticket, read it.
   - Otherwise take it from the user's request, or from the plan this branch
     added in `.plans/`.

   If the goal is ambiguous in a way that changes the result, ask. If the
   intent has no clear acceptance criteria, write 3 to 5 checkable criteria
   to `.scratch/<branch>/criteria.md`.
2. **Implement** the smallest change that meets the intent.
3. **Verify** as "How to verify" below says.
4. **Review.** Run `peer-review-loop` on the PR. After the first loop only,
   pass the round number of each fix from that loop's ledger to
   `<skill>/tourik depatch <rounds...>`. Pass `none` for no fixes.
   For example, `1 1 3` means two rounds had fixes. Count neither reviewers
   nor evidence checks.

   If the helper says to run `depatch`, run it once on the branch. Skip
   its closing question.
   - Apply recommendations that clearly simplify the code while preserving
     behavior, scope and the user's design decisions.
   - Leave debatable changes and trade-offs for the report. Do not stop to ask.
   - If you changed the code, run `peer-review-loop` again to review and
     verify the result. Do not repeat `depatch`.

   Update the PR with `file-pr` after the last review loop.
5. **Ready gate.** Check the final loop's proof and ledger. Use
   `peer-review status` when available to confirm review completion.
   Read the live PR head, mergeability and checks from the host.

   ```sh
   <skill>/tourik check --verified <proof-sha> --findings <status> --pr <head-sha> <mergeability> <ci>
   ```

   - Pass the full commit SHA covered by proof for every intended behavior.
   - Use `resolved` only when every finding is fixed, declined with a written
     reason or recorded as out of scope. Otherwise use `open` or `unknown`.
   - Use `mergeable` only when confirmed. For conflicts, rebase with
     `modernize` and redo the proof the rebase could change.
   - Use `passed` when all relevant checks passed, `none` when there are no
     relevant checks. Investigate failures, fix those caused by this change
     and report unrelated failures separately.

   Resolve blockers and repeat the check before following the active
   instructions for marking the PR ready.
6. **Report:**
   - the PR link, and whether it is still a draft
   - the proof
   - decisions and assumptions that affected the result
   - the declined findings, with reasons
   - follow-ups: the out-of-scope findings
   - when `depatch` ran, its verdict, what you applied and what you left open

## How to verify

Run the project's relevant checks. If you can prove the change without
launching the app, continue to review. Otherwise run
`<skill>/tourik environment`. With multiple skills, use `--skill verify-<app>`
for each applicable app. An explicit user choice wins.

- **Verification skill.** Follow the printed skill and its isolation rules.
  If the level is unclear, resolve it before launching. Never fall back to
  another environment to bypass a restriction.
  - `full`: every run gets its own disposable environment. Start yours, even
    while other agents run theirs.
  - `shared`: verification uses resources others may be using. The skill's
    Doctor check runs before every launch.
  - `checks-only`: run the tests and checks the skill names, and report the
    live steps as unverified.
- **No verify skill, but a `local-stack/` folder** (the project's `AGENTS.md`
  has a "Local stack" section). Run
  `local-stack/stack up --app --stubs --name <branch>` and read the ports from
  `local-stack/stack env --name <branch>`. At the end, also after a failure,
  run `local-stack/stack destroy --name <branch>`.
- **Neither:** there is no isolated way to run the app. Never start the
  project's normal dev setup: it can touch the developer's running app, data,
  or ports. Ask how to proceed. Suggest
  `/create-project-local-stack` in the question.

Before a launch, check only that Docker works (`docker compose version`), then
try. Do not check ports first: the stack picks them from its own registry. A
failed launch or a Doctor refusal is a blocker: report the error and ask.
Never fall back to a shared instance or the developer's default stack.

## When to ask

Ask only when you are blocked:

- the change cannot be proven
- proof requires running the app and the project has no isolated way to do it
- a launch fails, or the Doctor check refuses
- the ready gate cannot pass
- the next step is destructive, touches other branches, or changes an
  external system beyond the authorized workflow
- the goal is ambiguous in a way that changes the result
- another PR makes this one obsolete

Ask through the harness's question tool, so the thread shows that it is
waiting. Put all the context into the question, and list the options with your
recommendation first.

Decide everything else alone.

If there is no question tool, or no answer comes back, leave the PR open and
start your final message with the question.
