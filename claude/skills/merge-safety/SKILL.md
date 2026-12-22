---
name: merge-safety
description: >
  Decide whether a PR or a stacked-PR chain is safe to merge and deploy, before the human clicks
  merge. Checks half states, deploy ordering, old and new code running side by side, migrations,
  cross-repo and infra dependencies, config, rollback and mid-stack failure. Ends with a verdict
  and the exact merge order. Use for "can I merge this", "should I merge the whole stack", "is it
  safe to squash-merge the stack", "merge order?", "any risk deploying this", or /merge-safety.
  Read-only: never merges, approves, comments or deploys.
---

# merge-safety

The user merges; you tell them whether that is safe and in what order. Answer the questions they
would otherwise have to ask you one by one: half states, deploy risk, what breaks if one link fails.

**Verify everything against the real repo and live state.** Read the deploy config, the chart, the
workflow files and the PR diffs. Never answer from memory or from what the code "probably" does.
Every claim in the verdict points at the file, run or command that proves it.

## Inputs

PR URLs or numbers, or a GitHub stack (`gh stack view`, or the PR's "merge as a stack" panel). If
the user only says "the stack", find it from the current branch or the recent conversation.

## Step 1: Current state of every PR

For each PR, in stack order from bottom to top:

- Run `gh pr view <n> --json state,isDraft,reviewDecision,mergeable,baseRefName,headRefOid`.
- Run `gh pr checks <n>`.
- Note anything that blocks a merge: required human or CODEOWNER approval (a bot approval may not
  count), failing or pending checks, draft, conflicts, a base that is not the expected parent.
- Re-query; never reuse a status from earlier in the session.

## Step 2: How a merge becomes a deploy

Find out, per repo:

- **Trigger.** Does merging to the default branch deploy automatically (CD workflow, ArgoCD
  auto-sync, apply-on-merge in an infra repo)? Is a manual step needed (houston, `/apply` comment,
  `workflow_dispatch`)? Read the workflow files.
- **Commits per merge.** A squash-merged stack lands N commits. Does CD deploy every commit or only
  the head (concurrency, cancel-in-progress)? Each intermediate commit must be deployable on its own
  if CD deploys them one by one.
- **Migrations.** Do they run before the new code serves traffic (ArgoCD PreSync hook, Helm
  pre-upgrade, a separate job), alongside it, or after it? Read the chart template and its hook
  annotations, not just the values file.
- **Rollout.** Is it rolling (old and new pods side by side for minutes), blue/green, or a restart?
  For frontends: is the bundle immutable per release? Can open tabs keep running the old bundle for
  hours or days?

## Step 3: The old and new code coexistence window

During a rolling deploy, or while stale clients stay open, old and new code run at the same time.
For each change, ask whether OLD code survives what NEW code writes, and whether NEW code survives
what OLD code writes:

- New enum or status values, new union variants, new event types. Old code may fail to decode them.
  Check whether anything can actually write the new value during the window.
- New columns or fields read by new code. They must exist before that code runs (migration timing,
  step 2).
- Removed or renamed fields and columns. Old code still reads them, so they need an expand-then-
  contract sequence.
- Background-job argument shapes. A job enqueued by new code may be picked up by an old worker,
  and the reverse.
- API, GraphQL and proto contracts. Additive only? Old clients, mobile apps or other services may
  still call the old shape. Run a breaking-change check if the repo has one.
- Cache keys, serialized payloads and documents stored by one version and read by the other.

## Step 4: Dependencies outside the PRs

- **Infra.** IAM, buckets, queues, CORS and DNS the code needs. Are they applied, not just merged?
  Check the apply run or the resource itself.
- **Config and secrets.** New env keys present in the deploy values for every environment that
  deploys. Is a missing value safe (degrades) or fatal (boot crash)?
- **Cross-repo contracts.** Generated clients or schemas pulled from a registry, a gateway or a
  published package. Does the consumer need the producer merged, deployed and published first?
- **Feature flags.** Does the flag exist in the flag service, and with what default and targeting?
  What happens when the flag service is down (fail closed or open)?
- **Data.** Backfills, one-off tasks, or a sequence that must run after deploy.

## Step 5: Failure paths

- **Mid-stack failure.** If a merge or deploy fails partway, what state is production in? Is each
  layer safe on its own, or does layer N assume N+1?
- **Migration failure.** Does it block the rollout (old version keeps serving) or leave a partial
  schema? Is the migration transactional or concurrent and non-transactional?
- **Rollback.** Can the app be reverted while the migration stays applied (additive changes, yes;
  drops and renames, no)? Is there a kill switch (flag off) that is faster than a revert?
- **Blast radius when it goes wrong.** Who is affected: nobody (dormant), internal or test users,
  or everyone?
- **Observability.** Are alerts and monitors live before the risky part ships? If not, say what
  would go unnoticed.

## Step 6: Verdict

Reply in this shape and keep it short:

1. **Verdict:** safe to merge as a stack / safe one by one in this order / not yet, because of X.
2. **Table:** one row per concern from steps 2–5 that applies, with what you found and the proof
   (file:line, run link, command output). Skip concerns that don't apply.
3. **Steps:** a numbered list of exactly what the user does: approvals to get, merge order, waits
   between merges ("let CD deploy and confirm the migration job succeeded"), commands to run, and
   flags to create or keep off.
4. **Risks left:** anything you could not verify, and how the user can verify it.

Rules:

- Never merge, approve, comment, apply or deploy. Only recommend.
- Prefer "merge the whole stack" when every layer is backward compatible and deploys cleanly.
  Recommend one-by-one merges only for a concrete reason (e.g. a reader-first change that something
  can write during the rollout window, or a migration that must finish before code that runs outside
  the deploy).
- Use links for every PR, run and file you mention.
