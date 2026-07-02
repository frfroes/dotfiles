# Pup CLI Cheatsheet (Datadog)

## Authentication

```bash
pup auth login              # OAuth2 login
pup auth login --org myorg  # Multi-org login
pup auth status             # Check auth status
pup test                    # Test connection
```

## Logs

```bash
# Search logs
pup logs search --query 'service:migrator status:error' --from 1h --limit 50

# Aggregate (counts, stats)
pup logs aggregate --query 'service:migrator status:error' --compute count --from 1h
pup logs aggregate --query 'service:migrator' --compute count --group-by status --from 6h

# List log indexes
pup logs list
```

## Traces (APM)

```bash
# Search spans
pup traces search --query 'service:migrator' --from 1h --limit 50

# Aggregate traces
pup traces aggregate --query 'service:migrator' --compute 'avg(@duration)' --from 1h
pup traces aggregate --query 'service:migrator' --compute 'percentile(@duration,99)' --group-by resource_name --from 1h

# NOTE: durations are in NANOSECONDS (1s = 1_000_000_000, 5ms = 5_000_000)
pup traces search --query 'service:migrator @duration:>5000000000' --from 1h
```

## Monitors

```bash
pup monitors list --tags 'team:worms'
pup monitors search --query 'migrator'
pup monitors get <monitor-id>
pup monitors create --file monitor.json
```

## Metrics

```bash
pup metrics query --query 'avg:system.cpu.user{service:migrator}' --from 1h
pup metrics search --query 'migrator'
pup metrics list --prefix 'migrator'
```

## Dashboards

```bash
pup dashboards list
pup dashboards get <dashboard-id>
```

## Events

```bash
pup events search --query 'migrator' --from 1h
pup events list --from 1h
```

## Infrastructure

```bash
pup infrastructure hosts    # List hosts
pup tags list               # List all host tags
pup tags get <host>         # Get tags for a host
```

## Incidents & Cases

```bash
pup incidents list
pup incidents get <incident-id>
pup cases search --query 'migrator'
```

## SLOs

```bash
pup slos list
pup slos get <slo-id>
pup slos status <slo-id>
```

## Synthetics

```bash
pup synthetics tests list
pup synthetics tests get <test-id>
```

## Global Flags

| Flag         | Description                          |
|--------------|--------------------------------------|
| `--output`   | Output format: `json`, `table`, `yaml` (default: json) |
| `--from`     | Start time: `1h`, `30m`, `7d`, RFC3339, Unix ts        |
| `--to`       | End time (default: `now`)            |
| `--limit`    | Max results (varies by command)      |
| `--org`      | Named org session for multi-org      |
| `--yes`      | Skip confirmation prompts            |

## Query Syntax

**Logs:** `status:error`, `service:web-app`, `@attr:val`, `host:i-*`, `"exact phrase"`, `AND`/`OR`/`NOT`, `-status:info` (negation)

**APM:** `service:<name>`, `resource_name:<path>`, `@duration:>5000000000`, `status:error`, `operation_name:<op>`

## Tips

- Always specify `--from` explicitly
- Start with narrow time ranges (1h), widen if needed
- Use `logs aggregate` for counting instead of fetching all logs
- Filter by `service` first when investigating issues
- Use `--output table` for human-readable display
