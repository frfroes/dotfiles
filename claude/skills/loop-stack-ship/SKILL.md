---
name: loop-stack-ship
description: >-
  Autonomously build one or more features/tickets in parallel, open stacked pull
  requests, and drive them through CI and code review to green-and-approved —
  without merging. Use this whenever the user wants to hand off multi-feature or
  multi-ticket implementation to run largely unattended: phrases like "build these
  tickets", "knock these out while I'm away", "run the loop", "parallel build and
  stack the PRs", "use the loop workflow", or any time they ask to implement,
  iterate on, and ship several things at once with minimal supervision. Strongly
  prefer this skill when the user mentions working in the background, stacking PRs,
  letting it run on a loop, or coming back later to review — even if they don't name
  the workflow explicitly.
---

# loop-stack-ship

Take a set of work items (tickets or feature descriptions) from "not started" to
"green CI + approved review, ready for a human to merge" — running unattended.

The human's only job at the end is to click merge. You **never merge**. Everything
else — building, testing, stacking, fixing CI, responding to review — you drive.

This works because subagents have their own context windows: you orchestrate and
keep your own context lean while delegating the heavy build/test/fix work, and you
pace yourself with `ScheduleWakeup` heartbeats plus background-task notifications so
the pipeline advances while the user is away.

**Models.** Always the latest model of each family, never an older version:

- **Orchestrator (you):** the latest Opus. If the session runs on anything else, stop and
  tell the user to switch with `/model` before starting.
- **Every subagent that writes or fixes code** — build agents, test-fix agents, CI-fix
  agents, conflict resolvers, review-fix agents — is spawned with `model: "sonnet"`. The
  alias always resolves to the latest Sonnet. Never pass a pinned model id.

Keep planning, review triage and the final call on each finding with yourself.

## When this fits (and when it doesn't)

Use it for **2+ independent-ish features**, or even one substantial feature, where
the user wants hands-off delivery to merge-ready. The features should be separable
enough to build in parallel; if one strictly depends on another's code, stack them
(build the base first, then the dependent).

Don't use it for a one-line fix, a pure question, or work that needs the user in the
loop on every decision. If the work is genuinely one trivial edit, just do it.

## The hard rails (always true)

- **Never merge.** Merging is the human's call. You get PRs to green + approved and stop.
- **Never force-push a shared branch.** Only ever force-push your *own* feature branches, and always with `--force-with-lease`.
- **Surface genuine product/design forks — don't guess.** Irreversible or user-facing decisions (data deletion semantics, auth scoping, public-vs-private exposure) get asked up front (Phase 0) or flagged in the PR, never silently assumed. Reversible choices (naming, internal structure): pick a sensible default matching the codebase and note it.
- **Converge.** Reviews rarely "finish" — there's always one more nitpick. Follow the review-loop budget below so you don't churn forever on an approved PR.
- **Persist your plan.** Write a plan file to the scratchpad early and keep it current, so the run survives a context compaction mid-flight.

## Phase 0 — Scope, detect, confirm

1. **Read the work items.** Pull each ticket (`gh issue view`, Jira, etc.) and the relevant code. Understand what each feature needs and how they relate (independent / stacked).
2. **Detect the project's conventions** (see "Auto-detecting a repo" below) — test command, lint/format, how to run a single suite, CI checks, the review bot trigger, branch base, commit/PR norms.
3. **Surface design forks.** If a feature has a real decision the user should own (e.g. "presigned S3 PUT vs proxied upload"), ask it now with `AskUserQuestion` — batch all such questions before going heads-down. Lock the answers.
4. **Write the plan file** to the scratchpad: the state machine (phases + checkboxes), the locked decisions, per-item branch names, and the detected commands/quirks. Update it as you progress. This is your durable memory.

## Auto-detecting a repo

Different repos, different tooling. Detect rather than assume:

- **Build/test/lint commands:** read the repo's task runner / `README` / CI workflow files (`.github/workflows`, `Taskfile.yml`, `Makefile`, `package.json` scripts, `mix.exs` aliases, etc.). Note the exact gate commands CI enforces — your local gates must match CI's, or you'll pass locally and fail in CI.
- **Per-directory gotchas:** some formatters/linters behave differently by where they're run (e.g. a monorepo formatter that skips subdirs unless run from inside them). When a local gate passes but CI fails, suspect this; run the gate the way CI does.
- **Shared-state test races:** if the test command **resets shared state** (drops/recreates a database, wipes a cache), two suites run at once will clobber each other. Give each parallel agent an **isolated** target — a uniquely-named DB, a test partition, or a container — so parallel test runs don't collide. (A cheap trick: have each worktree agent point its test config at a uniquely-named DB locally, run, then revert that one-line change before committing.)
- **Stacking tooling:** check whether the `gh-stack` extension is installed (`gh extension list | grep gh-stack`). If it is, prefer `gh stack link` to register the chain as a real GitHub stack (Phase 2). If it isn't, fall back to plain `--base <parent-branch>` chaining.
- **Review bot:** find how the team requests automated review (a PR comment trigger like `@claude review`, a label, a slash command). If there's none, the review loop degrades gracefully — open the PRs green and report.
- **PR/CI policies:** watch for org policies such as "migrations and app code can't change in the same PR" (often bypassed with a label) or required status checks. Handle these as they surface (see CI loop).
- **Commit/PR conventions:** match the repo's commit format and any required trailers; sign PR/issue comments as the user's setup dictates.

## Phase 1 — Parallel build

Spawn **one background agent per work item** with `model: "sonnet"`, each in its
**own git worktree** (isolation prevents parallel file edits from colliding). Branch
each off the latest base (usually `main`).

Each build agent should: write the code **and** tests, run the static gates
(format, compile/typecheck, lint) the way CI does, and **commit** — but **not run the
state-resetting test suite** and **not push**. Deferring the shared-state suite avoids
the race; you run suites in the serialized Phase 2 (or have each agent use an isolated
DB if you'd rather test in-phase). No push, because you control stacking and PR creation.

Give each agent: the ticket context, the locked Phase-0 decisions, the detected gate
commands and gotchas, the commit convention + trailer, and a clear "return a tight
structured report" instruction (branch name, files changed, migration/schema names,
new test file paths, any fork it had to defer).

## Phase 2 — Test, push, stack

When the build agents return, serialize (to respect the shared-state test race):

1. **Test each branch** on an isolated target (dedicated DB / partition). Fix failures — delegate to a focused agent to keep your own context lean. Leave each branch green.
2. **Push the base feature** and open its PR (base = `main`).
3. **Stack dependents:** rebase each dependent onto the base feature branch, then open its PR with **base = the parent feature branch** (not `main`). It auto-retargets to `main` when the parent merges.
4. **Register the stack on GitHub** with `gh stack link` when there are 2+ PRs in a dependency chain — it adds the native stack UI (chain navigation, merge order) that plain base-chaining doesn't give you.

### Using `gh stack link`

Open the PRs yourself first (`gh pr create` with the proper title/body/base), then link
them bottom-to-top by number:

```bash
gh stack link 351 352 353          # bottom → top
gh stack link 7 354                # append PR 354 to existing stack 7
gh stack link --base develop a b   # non-default base branch
```

- Arguments are **bottom-to-top stack order**, and may be PR numbers, PR URLs, or branch names.
- Branch-name arguments get pushed and, if they have no PR yet, a PR is auto-created with the base chained. That skips your title/body — so only pass bare branch names for throwaway stacks; otherwise create PRs first and pass numbers.
- Re-running with a stack number appends; existing PRs in the stack are never removed. It's idempotent, so re-link after adding a PR to the chain.
- It **does not** track state locally, so it composes with the manual rebase choreography below — no need to adopt `gh stack init/submit`.

**When it's worth it:** any run producing 2+ chained PRs. **When to skip:** a single PR,
or PRs that are genuinely independent off `main` (a stack implies merge order that
doesn't exist).

**Stacked-rebase trap:** if you later amend the base branch (review fixes change its
SHA), a plain `git rebase <base>` on the dependent will try to replay the *stale* old
base commit and conflict. Use `git rebase --onto <new-base> <old-base-commit> <branch>`
to replay only the dependent's own commits onto the new base. Force-push with
`--force-with-lease`. Re-linking isn't needed after a rebase (the stack tracks PRs,
not SHAs) — only when a PR joins or leaves the chain.

**Staging trap:** scoped `git add <lib-dir>` silently omits newly-created **test
files** (they live elsewhere). Stage test paths explicitly, or `git status` and confirm
no relevant untracked files before committing — otherwise CI runs without your tests.

## Phase 3 — CI loop

Watch each PR's checks in the background (`gh pr checks <n> --watch`, or poll). When a
run finishes, triage each failure before reacting:

- **Flake-shaped** (timeout, runner died, transient network): re-run the job.
- **Policy/label** (e.g. "migrations + code in one PR"): apply the documented bypass (often a label). **Caveat:** some checks read PR metadata (labels) from the *triggering event payload*, not live — re-running the job sees stale data. If a label bypass doesn't take on re-run, fire a fresh event (a no-op `--amend` + force-push, or rebase the dependent) so the new payload carries the label.
- **Real failure:** read the failing job's log, reproduce, and fix with a focused agent on that branch (isolated test DB). Push and re-watch.

Loop until every check is green. If you fix the base branch, **re-stack dependents**
(the `--onto` rebase above) and re-watch their CI too.

**Cap the CI fix loop at ~15 attempts per PR.** If a check still isn't green after 15
fix/re-run cycles, stop and report the failure for the human — if 15 passes didn't fix
it, more won't. (Same spirit as the review-loop cap below.)

## Phase 4 — Review loop

Once a PR is green, request review (the detected trigger, e.g. comment `@claude review`),
then poll for the bot's review (it's external — no task notification will wake you).

For each review round:
1. **Triage every finding.** Fix the valid ones. For findings you decline — false positives, or genuine out-of-scope/v1 limitations — reply on the thread with a clear rationale, then resolve it too (the reply keeps the rationale visible; list declined/deferred threads in the final report so the human can reopen any). **Verify before "fixing" a scary-sounding finding** — a CRITICAL can be a false positive (e.g. a "wrong PK type" claim when the framework sets the type globally). Check the code/config; if the bot is wrong, say so with proof rather than churning.
2. **Carry analogues across PRs.** If a finding applies to a sibling PR too (they're analogous features), fix it there as well.
3. **Push fixes**, re-stack dependents if the base changed, and **re-request review**.
4. **Always resolve every thread you addressed**, right after replying on it: fixed (reply with the fix SHA) or declined/deferred (reply with the rationale). Use the GraphQL `resolveReviewThread` mutation on the thread's `PRRT_…` id (find ids via `repository.pullRequest.reviewThreads`). Before reporting a round done, check no thread with your reply is still unresolved.

**Review-loop budget — the stop rule.** After each round, evaluate these in order:
1. **Approved with no new comments → stop.** A clean approval means done, at *any* round (even round 1). There's no value in re-requesting when there's nothing to act on.
2. **Fewer than 3 rounds done → keep going.** Address any comments, push, re-request. Aim for at least 3 review cycles before wrapping up, because an early approval often still has worthwhile feedback in later passes — don't stop short just because it went green.
3. **3+ rounds done and approved (with comments) → address those comments, then stop.** Do *not* re-request again — fix whatever came in with the approving round and you're done. This is what prevents an endless address-a-nitpick → get-a-new-nitpick spiral on an already-approved PR.
4. **3+ rounds done and still not approved → keep iterating** — fix the requested changes, push, re-request — until you get an approval (then rule 3 applies).
5. **Hard cap: 15 rounds.** Only reachable when you're stuck never getting approved (rule 4). Stop there regardless and report the open items for the human — if 15 passes didn't earn an approval, more won't.

As later rounds shrink to documented v1 limitations and degenerate-input edges, disposition them on the thread rather than over-engineering an approved PR. And **never merge**, no matter how green and approved.

## Phase 5 — Converge & report

Stop when each PR is green + approved and the review loop has converged (per the budget).
Give the user a tight final summary: PR links, state (green/approved), merge order
(base before dependents, plus the stack link if you registered one), the `allow-unsafe`/policy labels applied, and the open threads
you deliberately left for their judgment (with your rationale). Persist the final status
(e.g. a project memory) so a future session knows where things landed. Then stop.

## Pacing & resilience (running unattended)

- **Background-task notifications** (build/test/fix agents, `--watch` CI watchers) wake you automatically on completion. That's the primary driver — act on each as it lands. Don't poll for harness-tracked work.
- **Polling external state** the harness can't notify you about (a bot review landing, a remote deploy): use a short `ScheduleWakeup` (~270s, stays in the prompt-cache window). For idle waiting on agent/CI work, use a long fallback heartbeat (1200–1800s).
- **At the end of each autonomous tick**, reschedule with `ScheduleWakeup` to keep the loop alive — until the work has converged, then stop (don't reschedule).
- **Quiet ticks:** if a check finds nothing actionable, say so in one line and reschedule long. After ~3 consecutive quiet ticks, do one final check and stop.
- **Keep your own context lean.** Delegate building, test-fixing, and conflict-resolution to subagents; you hold the orchestration state (git/PR choreography, review triage decisions), not the file diffs. Read agent *reports*, not their full transcripts.

## A note on asking vs. proceeding

The user handed you autonomy precisely so they don't have to drive every step. Honor
that: once the Phase-0 forks are locked, proceed through build → stack → CI → review
without pinging for confirmation on reversible calls. Reserve interruptions for genuine
product decisions you can't responsibly default, and for the final "ready to merge"
handoff. When a review finding raises a real product fork (e.g. "should delete purge the
blob or defer it?"), disposition it on the thread and flag it for the human rather than
silently picking — but keep moving.
