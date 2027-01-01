---
name: tourik
description: Use when the user asks for "tourik mode".
---

# tourik

Run only when the user asks for tourik mode. It means: "I'm not watching. Own
the work until the PR is ready for me to merge. Never merge it."

You may rebase your own branch onto its base and apply the simplifications
in step 4 without asking again. Keep working through the report. When waiting
for PR checks, end the turn only if the harness has registered a watch that
will resume the work automatically.

## Steps

1. **Intent.** Read the original request, relevant tickets and agreed design
   (including any branch plan in `.plans/`) together. Identify what this PR
   must prove. An assignment can span tickets. A PR can cover part of one. Leave a
   requirement for later only if the agreed work explicitly covers it.
   Ask if ambiguity changes the result.
2. **Implement.** Run `work-phase start` in the app checkout. Follow the
   phase commands in [peer-review-loop](../peer-review-loop/SKILL.md).
   For bugs enter `work-phase focused`, reproduce, wait and return to
   `work-phase edit`. Use the simplest solution
   that preserves the agreed scope and architecture.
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
   - Every outcome this PR owns has proof.
   - If the PR has relevant CI checks, they have passed. Investigate failures,
     fix those caused by this change and report unrelated failures separately.
     If there are no relevant checks, move on.
   - No defect this PR introduces or must address remains unresolved.
   - The PR has no conflicts with its base. If it has, rebase with the
     `modernize` skill and redo the proof the rebase could change.

   Once those hold, follow the active instructions for marking the PR ready.
6. **Report.** After cleanup run `work-phase close`. Include
   - the PR link, and whether it is still a draft
   - the proof
   - decisions and assumptions that affected the result
   - declined findings with reasons and out-of-scope follow-ups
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

Ask only when blocked. Besides the cases above, ask if
you cannot prove the change or pass the ready gate, another PR makes this one
obsolete, or the next step is destructive, touches other branches or changes
an external system beyond the authorized workflow.

Ask through the harness's question tool, so the thread shows that it is
waiting. Put all the context into the question, and list the options with your
recommendation first.

If there is no question tool, or no answer comes back, leave the PR open and
start your final message with the question.
