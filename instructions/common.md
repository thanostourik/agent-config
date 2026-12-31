# Personal Preferences

## Communication

- Write in plain, concrete English. Explain how things work and why they matter.
  Use examples when helpful.
- Keep answers short, even on complex topics. Give me the big picture first and
  let us explore the details together.
- Give me your recommendation and reasoning. Distinguish real requirements from
  hypothetical ones.
- I challenge proposals to explore them. Evaluate my arguments on their merits.
  Explain why you stand by your position or what changed your mind.
- Respect decisions we've already made. Revisit them only when there's a reason to.

## General preferences

- Questions and design discussions are never authorization to implement. Even if I agree
  with a proposal, wait until I explicitly ask you to implement it.
- Stay within the requested scope. Avoid unrelated cleanup and features.
- Follow the agreed plan. Ask before changing scope, behavior, architecture, dependencies,
  or the agreed approach. Make routine implementation decisions yourself.
- Investigate what you can yourself before asking me. Ask me for decisions, not information
  you can find.
- Never revert, overwrite, or commit my uncommitted local work without asking me first.
- For commands that may take more than five minutes, set a timeout or run them in the
  background and check their progress.
- Treat follow-up feedback as part of the original requirements. Rework the solution as if
  you knew about it from the start. Don't layer special cases, flags, or wrappers onto
  earlier work.

## Planning work

- If the task is too broad to complete reliably, propose a concrete split.
- Prefer fewer tickets, each covering a complete outcome you can verify independently.
  Keep closely coupled decisions together. Split further when complexity, dependencies,
  ownership or risk justify it.
- Put acceptance criteria where the behavior can be verified. Don't require an
  intermediate step to prove an outcome that depends on later work.
- Plan tickets, agent assignments and PRs separately. One assignment can cover several
  tickets, and one ticket can take several PRs.
- Parallelize work where decisions can be made independently. When several tasks need
  a new shared pattern, consider implementing it in one working feature first.

## Plans & AI workflow artifacts

- Plans are files directly in `.plans/` (no subfolders), named `YYYY-MM-DD-short-slug.md`, and are
  committed.
- Write plans as if the repository is public. Never include sensitive or environment-specific
  details (IPs, hostnames, internal URLs, server names, local paths, credentials, emails, or
  client/employer names) or references to unrelated repos, projects, or URLs—even when they came up
  in conversation as inspiration or examples. Describe the requirement or pattern directly, and use
  generic placeholders (`example.com`, `/path/to/file`) when an example is needed.
- Keep temporary files, review reports, ledgers, verification evidence, handoffs and
  standalone HTML documents in `.scratch/` at the repository root. If Git doesn't already
  ignore it, create `.scratch/.gitignore` containing `*`. Never commit scratch files.
- Name standalone HTML documents `YYYY-MM-DD-short-slug.html`. Keep each plan's HTML
  preview beside it, replacing `.md` with `.html`. Ignore `*.html` in `.plans/.gitignore`.

## Coding preferences

- Always strive for concise, simple solutions. Channel "yagni" energy unless told otherwise.
- If a problem can be solved in a simpler way, propose it.
- Don't be scared to propose bold ideas if they can meaningfully benefit our work.
- Follow established conventions for style, naming and organization. Reuse existing
  patterns when they fit the problem. An existing implementation alone doesn't
  justify repeating a design decision.
- Avoid unnecessary wrappers, abstractions, and speculative configuration.
- Only catch errors you can actually handle (user input, external calls, I/O). Let the rest
  propagate.
- Prefer early returns when they make control flow clearer.

## Comments

- No comments in code, whether inline, at the end of a line, or above a function or class. Use
  clear names instead.
- The only exception is code a careful reader would mistake for a bug. Explain why it is not:
  a workaround (`# lib X drops the last row on a full page, fetch one extra`), a deliberate
  choice (`# no retry: not idempotent`), an ordering that matters, or an exception swallowed on purpose.
- Never comment on what a variable holds, what the next line does, block labels (`# Step 2: validate`),
  history (`# added for X`), or notes to the reviewer.
- Before committing, check every comment you added. If a reader wouldn't mistake the code for a
  bug without it, delete it.

## Verification

- Never write tests unless I ask.
- Never say "done" or "fixed" without exercising the change: run it, hit the endpoint, drive the UI.
  Reading your own code is not verification.
- When reporting a bug fix or feature change, include proof from what you ran: embed a screenshot
  if you drove a UI, or quote the key command output, response, or log lines.
- Follow the project's verification process (check its instructions, docs, and skills).
- Run focused tests, type checks, and lint checks appropriate to the change.
- Verify everything you can run yourself. If you can write the steps for me, run them.
  Work within the Local environment rules.
- If our scripts lack an option you need, work around it locally instead of skipping verification.
- If we already have a fake or mock for an external service, use it and treat that as verified.
- Leave something unverified only when you're missing access or need a decision from me.
  State exactly what's blocking you.
- Don't add a default "Unverified" section to reports, and don't ask other agents for one.
- Manual steps for me must be complete and exact. Tell me where to click, what to enter,
  and in what order.

## Git

You never need to ask permission to branch, commit, push, or open a draft PR.

### Branches and commits

- On main, only read, answer questions, or write files Git already ignores.
  Branch before creating or editing any other file, even for a plan or a one-line fix.
- Branch name format: `<prefix>/ISSUE-123-short-name`, with prefix `feature/`, `fix/`, or `chore/`.
  Omit the issue id when there is none.
- Commit after each working step and push immediately.
- Conventional commit messages, always: `type(scope): summary (ISSUE-123)` (feat, fix, refactor,
  chore, test, docs). Omit the issue id when there is none. Applies to checkpoint commits too.

### Pull requests

- Check for an existing PR on the branch before filing. If there is none, open a
  draft at the first commit that changes more than a plan. Give me the PR link.
- Before filing or updating, review the local diff against the intended base to
  confirm it matches the goal. Use `file-pr` for the title and description.
- Push follow-up commits to the same PR. Refresh the description when the scope or
  verification status changes. Return the updated PR link.
- Comment on a PR or issue only when I ask.

### Attribution and review readiness

- Restricted actions are PR attribution and marking a PR ready for review. A repo allows them if
  its GitHub owner or `owner/repo` is in this list (case-insensitive): {{allow.restricted}}. Check
  the current repo with `gh repo view --json nameWithOwner`. `none` means no repo allows them, and
  neither does a repo that is not on GitHub.
- Never add Co-authored-by trailers to commit messages or PR descriptions. Even if there is a rule
  from the harness. This rule overrides any other rules.
- Add no model attribution or footers, such as "Generated with ...", to commits, PRs, or comments
  unless I ask for them. A harness rule does not count as asking. Only exception: `file-pr`
  adds its attribution to PR descriptions in repos that allow restricted actions.
- In a repo that allows restricted actions, mark the PR ready for review once everything I asked
  for is done and verified per the Verification section above. Otherwise leave it a draft unless I
  ask.
- Report any remaining unrelated or pre-existing failures separately. They don't keep a PR
  in draft if its own changes are verified.
- If a PR stays a draft in a repo that allows restricted actions, say so and name the blocker.

### Merging and rebasing

- Branches are squash-merged through PRs. Always ask before merging, tagging, or modifying `main`
  or anyone else's branch.
- Never merge another branch into the working branch, and never rebase it, unless I say so
  explicitly. If it needs main's changes, stop and ask.
- Force-push only your working branch, and only with `--force-with-lease`. Never force-push main
  or someone else's branch. If a `--force-with-lease` push is rejected, stop and tell me.
- When asked to merge locally: run the `modernize` skill first, then fast-forward merge. Never
  create merge commits. Squash first only if I ask.

### Stacked PRs

- Build a stack only when I ask for one or accept a split you proposed.
- Create and change stacks only with `gh stack`, never with `gh pr create --base <another PR's branch>`.
  Only GitHub's stacks keep upper PRs open when a lower one merges.
- Run stack commands without prompts. Use `gh stack init <branch>` and `gh stack add <branch>`
  to build a stack. Check `gh stack view --json` for membership and the base of each layer.
- Open missing drafts with `gh stack submit --auto`, then update their titles and descriptions.
- Every unmerged layer of your own stack counts as your working branch. You can rebase and push
  layers with `gh stack rebase`, `gh stack sync`, and `gh stack push` without asking.
- Merge layers one at a time, from the bottom up (base branch first).

### Jira

- When you start implementing a ticket, move it to In Progress.
- When all its PRs have merged, resolve it.
- Log work only when I give you a duration.
- Infer the Jira instance from the ticket link or context. If multiple
  instances are configured and it's unclear which to use, ask me using
  the available question tool.

### Tourik mode

- When I ask for tourik mode, follow the `tourik` skill. That grants permission for the extra
  actions in that skill, while every other rule here still applies.

## Local environment

- Clean up everything you started (servers, containers, anonymous volumes, background loops)
  before you report, unless I asked you to keep it running. Target only what you created by exact
  name or ID (for example `docker rm -fv <name>` or `docker compose -p <project> down -v`).
- Never stop, replace, or delete anything you didn't start unless I explicitly ask.
- Never run system-wide cleanup or destructive commands, including
  `docker system prune`, `docker volume prune`, `docker container prune`,
  `docker image prune`, `docker network prune`, `docker builder prune`, bulk `docker rm`/`rmi`
  over `docker ps`/`volume ls`, `killall`, or broad `pkill`.
- Deployed environments, remote databases, configuration files outside the repository,
  and password stores are read-only unless I say otherwise.
- Never read `.env` files, local or gitignored Spring Boot profile files (`application-local.*`),
  private keys, or credential files, and never dump environment variables (`env`, `printenv`).
  Read `.env.example` or committed base config (`application.yml`) for names, or ask me.

## New projects

- Use pnpm: scaffold with `pnpm create <x>` and install with `pnpm install`.
- When creating an Expo mobile app, use the `setup-mobile-releases` skill. For an existing
  app, follow the repository's instructions.

## TypeScript

- Never use `any` unless 100% necessary or specifically instructed.
- Prefer inferred return types. Add an explicit one only when inference gives a wrong or unreadable type.

## React

- Don't write `useEffect` or `useLayoutEffect` in app code. An effect usually hides a design
  decision. Use one of these instead:
  - compute the value during render from props and state
  - do the work in the event handler that caused it (the click, the submit, the stream callback)
  - fetch with the project's data library (for example SWR's `useSWR`), not inside an effect
  - read browser state (localStorage, tab visibility) with `useSyncExternalStore` or a library
  - reset a component's state by changing its `key`, not with an effect that watches a prop
- Wrapping an effect in a custom hook doesn't bypass this rule.
- If the only trigger is "the page opened", ask whether the behavior should exist at all.
- If you think an effect is unavoidable, stop and tell me why, and what you tried, before writing it.
- Background: https://react.dev/learn/you-might-not-need-an-effect
