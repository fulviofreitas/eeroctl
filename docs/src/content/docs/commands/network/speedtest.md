---
title: "eero network speedtest"
description: "Reference for eero network speedtest: start a speed test on the network's gateway eero, show the latest result, and list past results with optional time-window and limit filters."
sidebar:
  label: "speedtest"
---

The `eero network speedtest` commands start a speed test on the network and read back its
results. The test runs on the eero side, not on the computer where you run eeroctl, so it measures
the internet connection of the network. For troubleshooting workflows that use these commands, see
[Diagnostics](/guides/diagnostics/). For bandwidth used over time rather than link speed, see
[`eero network usage`](/commands/network/usage/).

## Commands

| Command | Description |
|---|---|
| [`eero network speedtest history`](#eero-network-speedtest-history) | List past speed test results, optionally limited by count or time window. |
| [`eero network speedtest run`](#eero-network-speedtest-run) | Start a new speed test; results arrive about a minute later. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network speedtest show`](#eero-network-speedtest-show) | Show the most recent speed test result. |

## Reference

### `eero network speedtest history`

Lists past speed test results in the order the API returns them. Use `--limit` to cap the
number of entries and `--start`/`--end` to restrict the time window; with none of them, the API
decides how many entries to return. Each entry is shown as the API returns it. In `table`, `list`,
and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and
`yaml` output the full payload.

```console title="Synopsis"
eero network speedtest history [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--limit` | integer (≥ 1) | — | Maximum number of entries to return. |
| `--start` | ISO-8601 UTC timestamp | — | Start of the window, for example `2026-09-21T00:00:00Z`. The trailing `Z` is required; other formats exit with code 2. |
| `--end` | ISO-8601 UTC timestamp | — | End of the window, in the same format as `--start`. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network speedtest history --limit 5
eero network speedtest history --start 2026-09-01T00:00:00Z --end 2026-09-08T00:00:00Z --output json
```

### `eero network speedtest run`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Starts a new speed test on the network. The command doesn't ask for confirmation and doesn't
wait for the test to finish: the API accepts the request and runs the test in the background. In
the default output it prints
``Speed test started; results in ~1 min via `eero network speedtest history --limit 1` ``.
With `--output json`, it prints the envelope instead, with an empty `data` object.

This command has no local options. To target a network other than your preferred one, or to
request JSON, put the global options before the command path.

```console title="Synopsis"
eero network speedtest run [OPTIONS]
```

```bash
eero network speedtest run
# About a minute later
eero network speedtest show
```

```bash
eero --network-id YOUR-NETWORK-ID --output json network speedtest run
```

### `eero network speedtest show`

Shows the most recent speed test result: download and upload speed in Mbps, latency in ms, and
when the test ran. It reads the same list as `history --limit 1` and takes the newest entry. If
the network has no results yet, the command exits with code 0: table output prints
`No speed test results available`, `json` and `yaml` print the envelope with `data` set to `null`,
and `list` and `text` print nothing.

This command has no local options; put `--network-id` or `--output` before the command path.
It recognizes `json` and `yaml` (envelope with the raw result) and `list` (key/value lines). Any
other format, including `text`, shows the default panel when there is a result.

```console title="Synopsis"
eero network speedtest show [OPTIONS]
```

```bash
eero network speedtest show
eero --output json network speedtest show | jq '.data.down.value'
```

## Output formats

| Command | `--output` support | `schema` |
|---|---|---|
| `eero network speedtest history` | All formats, local or global option | `eero.network.speedtest.history/v1` |
| `eero network speedtest show` | Global option only; `json`, `yaml`, and `list` are honored, other values show the panel; with no results, `text` is honored too | `eero.network.speedtest.show/v1` |
| `eero network speedtest run` | Global option only; only `json` is honored, other values print the status line | `eero.network.speedtest.run/v1` |

See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "no results available" | All |
| `1` | Unexpected or rate-limit error | All |
| `2` | Invalid usage: malformed `--start`/`--end`, `--start` not before `--end`, `--limit` below 1, or another Click usage error | All; the value checks apply to `history` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
