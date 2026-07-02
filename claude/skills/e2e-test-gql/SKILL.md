---
user-invocable: true
name: e2e-test-gql
description: "End-to-end / smoke test the website-builder-backend GraphQL doc-plane against a LOCAL running gql app by POSTing operations with gateway-style identity headers, then verifying the effect against the local dev Postgres. Use when asked to e2e-test, smoke-test, or 'actually call' a GraphQL query/mutation locally, validate a resolver end-to-end, or confirm a schema/resolver change persists correctly. Trigger on phrases like 'e2e test the graphql', 'test the gql endpoint locally', 'drive the GraphQL API', 'call createSite locally', 'verify the mutation against the DB', 'smoke test the subgraph'. For PROD/STAGING gRPC use e2e-test-rpcs instead; this skill is local GraphQL only."
---

# E2E-test the GraphQL doc-plane locally

POST operations to the locally-running `website_builder_backend_gql` app with the
identity headers the partners gateway forwards, then verify the effect by reading
the local dev Postgres. This exercises the full path: HTTP → Absinthe middleware
(auth from headers) → resolver → domain API → DB.

This is the **local** counterpart to `e2e-test-rpcs` (which hits prod gRPC via the
houston bastion). Here everything is local: the gql endpoint and the dev DB.

## 1. Prerequisites

- **The gql app must be running.** From `src/`:
  `ASDF_ERLANG_VERSION=28.4.2 iex -S mix start website_builder_backend_gql --no-halt`
  (the `ASDF_ERLANG_VERSION` override is needed while `.tool-versions` pins an Erlang
  the machine doesn't have installed; drop it once `asdf install erlang <pinned>` is done).
  It's a long-running boot — the **user** runs it, not the assistant. Confirm it's up:
  `curl -s localhost:8080/graphql -H 'content-type: application/json' -d '{"query":"{__typename}"}'`
  should return `{"data":{"__typename":"RootQueryType"}}`.
- **Local infra up** (`task start-local-infra` from repo root) and migrated
  (`mix ecto.migrate` from `src/`).
- **`:5432` must be THIS repo's Postgres**, not another project's. Check
  `docker ps | grep website-builder-backend-db-1` shows it bound to `:5432`. If
  `app-migrator-db-1` (or anything else) holds `:5432`, stop it first — running
  against the wrong DB invalidates every assertion.
- Tooling: `curl`, `jq`, `psql` on PATH.

## 2. The two helpers

Define these once per session, then reuse:

```bash
GQL() {   # GQL <query> [variables_json] [provider_id] [employee_id]
  # NOTE: `${3-...}` (no colon) defaults only when the arg is UNSET — pass an
  # explicit '' to send an empty identity header and exercise the UNAUTHORIZED path.
  local q="$1" v="${2:-{\}}" prov="${3-3021320}" emp="${4-7001}"
  curl -s -X POST http://localhost:8080/graphql \
    -H 'content-type: application/json' \
    -H "x-provider-id: ${prov}" -H "x-employee-id: ${emp}" \
    -d "$(jq -nc --arg q "$q" --argjson v "$v" '{query:$q, variables:$v}')"
}

DB() { PGPASSWORD=postgres psql -h localhost -U postgres -d website_builder_backend_dev -tAc "$1"; }
```

## 3. Conventions (local GraphQL)

- **Identity comes from headers, never from args.** `x-provider-id` (numeric Fresha
  provider id) and `x-employee-id` are what the gateway forwards; the resolver reads
  them into context. Omit `x-provider-id` to test the `UNAUTHORIZED` path.
- **Operations are UNPREFIXED locally.** The `WebsiteBuilder_` type/field prefix is
  added gateway-side by Mesh — locally it's `createSite`, `site`, `archiveSite`, etc.
- **GraphQL enums are SCREAMING_SNAKE** (`NEVER_PUBLISHED`, `HOME`); the **DB stores
  them as lowercase text** (`never_published`, `home`). Assert the right form on each side.
- **`providerId` comes back as a string** in JSON (it's an `ID`); compare against the
  header value as a string.
- **Errors** carry `extensions.code` (`UNAUTHORIZED` / `BAD_USER_INPUT` /
  `UNPROCESSABLE` / `FORBIDDEN` / `INTERNAL_SERVER_ERROR`). Stubbed M2–M4 ops return
  `code: "UNPROCESSABLE"` with `extensions.errorCodeDetail: "NOT_IMPLEMENTED"` — a
  good negative assertion today that flips to a real one the day the op is implemented.
- **Use a fresh / dedicated numeric provider id per run** (e.g. `$((9000000 + RANDOM))`)
  so one-site-per-provider semantics don't collide across runs. The dev DB is not reset
  between runs — assert on the rows you just created, not on a clean slate.

## 4. Run a lifecycle, chaining calls

Capture ids from one response, feed the next; assert both the JSON payload **and**
the persisted rows. Generic shape:

```bash
P=$((9000000 + RANDOM))                      # fresh test provider

resp=$(GQL 'mutation { createThing { thing { id status } } }' '{}' "$P")
id=$(jq -r '.data.createThing.thing.id' <<<"$resp")

# API assertions
[ "$(jq -r '.errors // empty' <<<"$resp")" = "" ] && echo "ok: no errors"
[ "$(jq -r '.data.createThing.thing.status' <<<"$resp")" = "ACTIVE" ] && echo "ok: status"

# DB assertions (note: lowercase enum in the DB)
[ "$(DB "select status from things where id='$id'")" = "active" ] && echo "ok: persisted"
```

For variables, pass a JSON object as the 2nd arg:
`GQL 'mutation A($input: ArchiveSiteInput!){ archiveSite(input:$input){ site{ status } } }' "{\"input\":{\"siteId\":\"$id\"}}" "$P"`

Negative cases: assert `extensions.code`, not the data — e.g. call with a different
provider id for cross-tenant, or drop `x-provider-id` for `UNAUTHORIZED`.

## 5. Verify against the dev DB

Responses can echo input — confirm the write landed. Useful columns:

- `sites(id, provider_id, status, published_site_revision_id, created_at, updated_at)`
  — `status` text: `never_published | published | unpublished | archived`.
- `pages(id, site_id, provider_id, kind, path)` — `kind` text: `home | content_page`;
  `(site_id, path)` is unique.

Baseline-then-effect is the strongest check: count rows before, assert the delta after.

## Cautions

- **Local writes persist** to `website_builder_backend_dev`. Harmless, but they
  accumulate. To reset between exploratory runs: `mix ecto.reset` from `src/`
  (drop+create+migrate), or `DB "truncate sites cascade"`.
- **Don't fabricate identity the resolver wouldn't see** — always go through the
  headers, never invent a context the gateway can't actually forward.
- This skill never touches prod. For prod/staging, switch to `e2e-test-rpcs`.

## Worked example: createSite (verified)

```bash
GQL() { local q="$1" v="${2:-{\}}" prov="${3-3021320}" emp="${4-7001}";
  curl -s -X POST http://localhost:8080/graphql -H 'content-type: application/json' \
    -H "x-provider-id: ${prov}" -H "x-employee-id: ${emp}" \
    -d "$(jq -nc --arg q "$q" --argjson v "$v" '{query:$q, variables:$v}')"; }
DB() { PGPASSWORD=postgres psql -h localhost -U postgres -d website_builder_backend_dev -tAc "$1"; }

P=$((9000000 + RANDOM))
resp=$(GQL 'mutation { createSite { site { id providerId status } homePage { kind path } } }' '{}' "$P")

jq -e '.errors == null' <<<"$resp"                                   # no GraphQL errors
[ "$(jq -r .data.createSite.site.status      <<<"$resp")" = NEVER_PUBLISHED ]
[ "$(jq -r .data.createSite.site.providerId  <<<"$resp")" = "$P" ]   # echoes the header
[ "$(jq -r .data.createSite.homePage.kind    <<<"$resp")" = HOME ]
[ "$(jq -r .data.createSite.homePage.path    <<<"$resp")" = / ]

id=$(jq -r .data.createSite.site.id <<<"$resp")
[ "$(DB "select status from sites where id='$id'")" = never_published ]   # lowercase in DB
[ "$(DB "select provider_id from sites where id='$id'")" = "$P" ]
[ "$(DB "select count(*) from pages where site_id='$id'")" = 1 ]
[ "$(DB "select kind||' '||path from pages where site_id='$id'")" = "home /" ]
```

Negative checks for the same op:

```bash
# missing identity -> UNAUTHORIZED
GQL 'mutation { createSite { site { id } } }' '{}' '' | jq -r '.errors[0].extensions.code'
# a stubbed op -> UNPROCESSABLE / NOT_IMPLEMENTED
GQL '{ currentSite { id } }' '{}' "$P" | jq -r '.errors[0].extensions | "\(.code) \(.errorCodeDetail)"'
```
