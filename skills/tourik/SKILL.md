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

1. **Intent.** Find what the change must do:
   - When the user gives a Jira ticket, read it.
   - Otherwise take it from the user's request, or from the plan this branch
     added in `.plans/`.

   If the goal is ambiguous in a way that changes the result, ask. If the
   intent has no clear acceptance criteria, write 3 to 5 checkable criteria
   to `.scratch/<branch>/criteria.md`.
2. **Implement.** Run `work-phase start` in the app checkout. Follow the
   phase commands in [peer-review-loop](../peer-review-loop/SKILL.md).
   For bugs enter `work-phase focused`, reproduce, wait and return to
   `work-phase edit`. Implement the smallest change.
3. **Check the change.** Enter `work-phase focused` for focused checks using
   "How to verify". Wait, enter `work-phase edit` and commit. Reserve regression for step 5.
4. **Review.** Run one `peer-review-loop`. After two rounds with fixes,
   before the next review, enter `work-phase analysis` and run `depatch`
   once. Skip its closing question. Wait for the report. Apply clear
   simplifications that preserve scope, behavior and user decisions in
   the edit phase. Check and commit them before the next round. Skip
   optional edits without a round left. Report trade-offs. Never restart
   the round count.
5. **Ready gate.** After review, follow "Verify the result" in
   `peer-review-loop` once. Update the PR with `file-pr`. All of this
   must hold on the latest commit:
   - Every intended behavior has proof.
   - If the PR has relevant CI checks, they have passed. Investigate failures,
     fix those caused by this change and report unrelated failures separately.
     If there are no relevant checks, move on.
   - Every review finding is fixed, declined with a written reason, or
     recorded as `out of scope` by `peer-review-loop`.
   - The PR has no conflicts with its base. If it has, rebase with the
     `modernize` skill and redo the proof the rebase could change.

   Once those hold, follow the active instructions for marking the PR ready.
6. **Report.** After cleanup run `work-phase close`. Include
   - the PR link, and whether it is still a draft
   - the proof
   - decisions and assumptions that affected the result
   - the declined findings, with reasons
   - follow-ups: the out-of-scope findings
   - when `depatch` ran, its verdict, what you applied and what you left open

## How to verify

Run the project's relevant checks. If you can prove the change without
launching the app, continue to review. Otherwise find out how to run it safely:

- **A `verify-<app>` skill** in `.agents/skills/` or `.claude/skills/`. Its
  Isolation section says `Isolation level: full | shared | checks-only`.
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
