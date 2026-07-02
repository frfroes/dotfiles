---
user-invocable: true
name: e2e-test-rpcs
description: "End-to-end / smoke test a Fresha service's gRPC RPCs against a live environment (production or staging) by calling them over the wire through the houston gRPC relay bastion, then verifying the result against the real DB. Use when asked to e2e-test, smoke-test, or 'actually call' a service's RPCs in prod/staging, validate a deployed gRPC endpoint, or confirm a contract change works on real infrastructure. Trigger on phrases like 'e2e test the RPCs', 'test in prod', 'call the RPC on production', 'smoke test the gRPC service', 'verify against real DB'."
---

# E2E-test gRPC RPCs via the houston bastion

Call a service's RPCs over the wire against a live environment using `houston proto invoke-rpc`, then verify the effect by reading the real DB. This exercises the full path: wire → interceptors → server → domain → DB.

**Do NOT use `houston console` (kubectl-exec into a prod pod) for this — it's blocked for prod.** The bastion is the supported path.

## 1. Prerequisites

- **houston prod access.** If a call errors with `failed to get shared config profile, fresha-production-on-call`, you're not authenticated for the prod cluster — ask the user to authenticate (it's interactive; they run it).
- **The method must be relay-enabled and deployed.** Each RPC must carry `option (fresha.grpcrelay.v1.access) = RELAY_ACCESS_ANY_ENGINEER;`. If a call returns `PERMISSION_DENIED: ... is not relay-accessible`, the method isn't opted in. Enable it with the `grpc-relay:enable-grpc-relay` skill (from the `grpc-relay@fresha-tools` plugin), then **merge + deploy** — the bastion reads the annotation from the service's **live reflection descriptors**, so a registry publish alone is not enough; the app must redeploy.

## 2. Discover the surface

```bash
houston proto list --matching <name>          # find services/methods
houston proto describe <service>              # full schema for a service/method
```

## 3. Invoke

```bash
houston proto invoke-rpc <service-match> <Method> --env production --data '<json>'
```

- `<service-match>` matches app/display/full proto name (case-insensitive). If it errors `ambiguous service`, use the specific service name (e.g. `WebsiteBuilderBackendService`, not `website_builder_backend`).
- `--env` is required (`production` | a staging env). Prod is routed through the bastion (no local AWS creds needed beyond houston auth).
- Output is always JSON: `response`, `status_code` (`OK` / `NOT_FOUND` / `INVALID_ARGUMENT` / ...), `latency_ms`, `message`.

### Request JSON conventions (proto JSON)

- `fresha.types.UUID` fields are objects: `{"value": "019ef...-..."}`.
- `fresha.types.InstantUTC`: `{"datetimeInUtc": "2026-..Z"}`.
- Numeric ids (e.g. `provider_id`) are plain numbers in the **request body**: `"provider_id": 3021320`.
- Enums are the full SCREAMING_SNAKE name (e.g. `"SITE_STATUS_ARCHIVED"`).
- Field names: snake_case is accepted on input; responses come back camelCase (`providerId`, `siteId`, `totalSize`, `nextPageToken`).

## 4. Run a lifecycle, chaining calls

Capture ids from one response and feed the next; assert each `status_code`. Template (a create→get→list→archive→negative-cases lifecycle):

```bash
RPC() { houston proto invoke-rpc <Service> "$1" --env production --data "$2"; }

create=$(RPC CreateThing '{"provider_id": <TEST_ID>, ...}')
id=$(echo "$create" | jq -r '.response.thing.id.value')

RPC GetThing   "{\"id\": {\"value\": \"$id\"}, \"provider_id\": <TEST_ID>}"
RPC ListChildren "{\"parent_id\": {\"value\": \"$id\"}, \"provider_id\": <TEST_ID>, \"page_size\": 50}"
RPC ArchiveThing "{\"id\": {\"value\": \"$id\"}, \"provider_id\": <TEST_ID>}"

# negative cases — assert the status_code, not response
RPC GetThing   "{\"id\": {\"value\": \"$id\"}, \"provider_id\": <OTHER_ID>}"   # cross-tenant -> NOT_FOUND
RPC CreateThing '{...without provider_id...}'                                  # -> INVALID_ARGUMENT
```

A non-`OK` final call makes the shell exit non-zero — that's expected when the last step asserts an error; read the JSON, don't trust the exit code.

## 5. Verify against the real DB (read-only)

RPC responses can echo input — confirm the write actually landed:

```bash
houston psql <env> <database> -- -c "SELECT ... FROM <table> WHERE ...;"
```

`houston psql` needs `<namespace> <database>` (e.g. `production website_builder_backend`); connects read-only (`human_ro`). Capture row counts **before** the test (expect baseline) and **after** (expect your rows, with the right column types/values). This is what proves it's real, not mocked.

## Cautions

- **Real writes.** Calls hit production data and are **logged**. Use a dedicated **test id** the user provides; never target real customer/provider data.
- **Residue.** Mutations persist. Many services have no hard-delete RPC — e.g. an archive leaves an `archived` row you can't remove via the API. Tell the user what's left behind.
- **Be sensible** about which mutations you invoke; prefer reads + a single create you then archive.

## Worked example: website-builder-backend

```bash
# create a site for test provider 3021320, then walk the lifecycle
houston proto invoke-rpc WebsiteBuilderBackendService CreateSite --env production \
  --data '{"provider_id": 3021320, "template": ""}'
# -> response.site.id.value, providerId 3021320, status SITE_STATUS_NEVER_PUBLISHED

houston proto invoke-rpc WebsiteBuilderBackendService GetSite --env production \
  --data '{"id": {"value": "<ID>"}, "provider_id": 3021320}'
houston proto invoke-rpc WebsiteBuilderBackendService ListPages --env production \
  --data '{"site_id": {"value": "<ID>"}, "provider_id": 3021320, "page_size": 50}'
houston proto invoke-rpc WebsiteBuilderBackendService ArchiveSite --env production \
  --data '{"id": {"value": "<ID>"}, "provider_id": 3021320}'

# verify in the DB
houston psql production website_builder_backend -- \
  -c "SELECT id, provider_id, status FROM sites ORDER BY created_at;"
```
