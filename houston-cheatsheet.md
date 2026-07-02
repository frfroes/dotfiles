# Houston CLI Cheat-Sheet

Internal Fresha developer CLI. Docs: houston.fresha.com

## Update

```bash
houston update                 # Update to latest (via asdf) and set global
```

## Auth

```bash
houston auth                   # Authentication to external services
```

## Deploy

```bash
houston x deploy <app> <namespace>
houston x deploy b2b-marketing-spa staging
houston x deploy b2b-marketing-spa@<branch> staging
houston x deploy b2b-marketing-spa#<pr-number> staging
```

Options:
- `--app-name <name>` — required for multi-app repos
- `--cluster <cluster>` — override auto-resolved cluster
- `--override <overrides>` — e.g. datadog, ecto-metrics
- `--parameter <key=value>` — additional template params

## Releases

```bash
houston x releases <app>                # List releases
houston x cancel-release <app>          # Cancel in-progress release
houston x rollback <app> <namespace>    # Rollback
```

## Deployment Manifests (Skiff)

```bash
houston skiff <app-repo-ref> <namespace>       # Render manifests
houston skiff-diff                              # Diff configs across revisions
houston x lock                                  # Manage deployment ref locks
```

## Infrastructure

```bash
houston aws-shell <profile>            # Shell with AWS credentials
houston kuttle                         # sshuttle tunnel to k8s clusters
houston console <app>                  # Shell on a running pod
houston psql                           # psql against RDS PostgreSQL
houston redis                          # redis-cli against Redis Cloud
houston pgbouncer                      # PGBouncer admin commands
houston dba                            # Database administration
```

`houston psql` ambiguous-instance: if you get `failed to match an instance: ambiguous`, pass the explicit RDS instance name:

```bash
houston psql production customers-production-1 -- -c "SELECT 1"
```

## Ad-hoc Tasks

For running operational scripts (backfills, bulk updates) against deployed services. Each app exposes them via `run_task.sh` calling `mix eval "App.Runner.<task_name>()"`.

```bash
houston task ls --service <svc>        # List recent runs
houston task get <run-id>              # Run details (params, status, exit code, DD logs URL)
houston task run <service> <task> -p KEY=VALUE -w   # Run + wait
houston task upload <env> <file>       # Upload file → S3, prints URL
houston task cancel <run-id>           # Stop a running task
```

The service name is the **Kubernetes deployment name** (e.g. `customers`, `partners-api`, `checkout-web`), not the GitHub repo name. Tab-complete works.

### CSV-driven tasks — the URL gotcha

`houston task upload production foo.csv` returns an **`s3://` URL**. The Elixir task does `HTTPoison.get!(url)` which **can't fetch `s3://`** — fails with `:nxdomain`. Convert to the region-specific HTTPS URL before passing as `CSV_URL`:

```
s3://fresha-run-task-tmp-production/tmp/XYZ.csv
→ https://fresha-run-task-tmp-production.s3.us-east-1.amazonaws.com/tmp/XYZ.csv
```

(Same path; just swap the protocol+host. Region subdomain matters — `s3.amazonaws.com` without the region returns 403.)

```bash
S3URL=$(houston task upload production data.csv | tail -1)
HTTPS_URL=$(echo "$S3URL" | sed 's|s3://fresha-run-task-tmp-production/|https://fresha-run-task-tmp-production.s3.us-east-1.amazonaws.com/|')
houston task run customers my_task -p CSV_URL="$HTTPS_URL" -w
```

### Reading task logs (via pup)

```bash
pup auth login                                                          # one-off
pup logs search --query 'kube_job:task-run-<id>' --output table         # all logs
pup logs search --query 'kube_job:task-run-<id> @msg:Reassigning'       # filter by message
```

## Kafka & Connectors

```bash
houston kafka                          # Interact with Kafka clusters
houston connectors                     # Manage Kafka Connect clusters
houston debezium                       # Manage Debezium CDC
```

## Protobuf

```bash
houston buf                            # Helpers for buf tooling
```

## Discovery

```bash
houston who                            # Look up people, teams, ownership
houston x directory                    # Directory of people/teams/services
houston x repos                        # Work with surgeventures repos
houston x repodoctor                   # Analyze repo for standards compliance
```

## Other

```bash
houston x workspace                    # Manage multi-repo workspaces
houston x deploy-local                 # Deploy from local
houston x bundle-config                # Manage bundle configurations
houston x work                         # Prompt AI to work in a git worktree
houston megamoji                       # Slack emoji codes / tiled images
```

## Flags

- `--debug` — enable debug logging
- `-h, --help` — help for any command
- `-v, --version` — print version
