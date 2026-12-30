---
title: "eero troubleshoot"
description: "Reference for eero troubleshoot: check internet connectivity, run a network health check across the mesh, devices, and Eero Plus status, start the eero network diagnostics, and the placeholder ping and trace commands."
sidebar:
  label: "troubleshoot"
---

The `eero troubleshoot` commands help you find out why a network misbehaves. `doctor` runs a
health check across the network status, the eeros in the mesh, connected devices, the diagnostics
endpoint, and Eero Plus; `connectivity` shows the internet connection at a glance; and
`diagnostics run` starts the eero network diagnostics. For a walkthrough, see
[Diagnostics](/guides/diagnostics/). Related commands: [`eero network`](/commands/network/) for
network status and routing, [`eero eero`](/commands/eero/) for individual eeros, and
[`eero network speedtest`](/commands/network/speedtest/) for speed tests.

:::note[`ping` and `trace` are placeholders]
The Eero API offers no ping or traceroute, so `eero troubleshoot ping` and
`eero troubleshoot trace` don't contact the target you pass. They print a note, read the network's
diagnostics (and, for `trace`, its routing), and show where results would appear.
:::

## Commands

| Command | Description |
|---|---|
| [`eero troubleshoot connectivity`](#eero-troubleshoot-connectivity) | Show the network status, public IP address, ISP, and internet health. |
| [`eero troubleshoot diagnostics run`](#eero-troubleshoot-diagnostics-run) | Start the eero network diagnostics, optionally for one device or symptom. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero troubleshoot doctor`](#eero-troubleshoot-doctor) | Run a health check of the network, mesh, devices, diagnostics endpoint, and Eero Plus status. |
| [`eero troubleshoot ping`](#eero-troubleshoot-ping) | Placeholder: show the network diagnostics instead of pinging a host. |
| [`eero troubleshoot trace`](#eero-troubleshoot-trace) | Placeholder: show the network routing instead of tracing a route. |

## Reference

### `eero troubleshoot connectivity`

Shows the network's connectivity: the network status (green when online or connected, red when
offline), the public IP address, the ISP name, and, when the API reports it, the internet health
status. The command reads the network record and the network's diagnostics; in `json`, `yaml`, and
`text` output, it includes the diagnostics data as returned by the API.

```console title="Synopsis"
eero troubleshoot connectivity [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero troubleshoot connectivity
eero troubleshoot connectivity --network-id YOUR-NETWORK-ID --output json
```

### `eero troubleshoot diagnostics run`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Asks the Eero API to start a diagnostics run on the network, optionally focused on one device or
symptom. This is a low-risk write, so it doesn't ask for confirmation, but it prints a note that
the write hasn't been verified against a live network by eero-api and suggests checking the
result with `eero troubleshoot doctor`. On success it prints `Diagnostics run started.`; the run
itself happens on the network, and the command doesn't wait for or show its results.

```console title="Synopsis"
eero troubleshoot diagnostics run [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--device` | text | — | The device to focus the diagnostics on. The value is passed to the Eero API as given; eeroctl doesn't look it up. |
| `--symptom` | text | — | A symptom identifier, passed to the Eero API as given. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | Accepted for consistency with other writes. This command never prompts, so it has no effect. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero troubleshoot diagnostics run
eero troubleshoot diagnostics run --device YOUR-DEVICE-ID
```

### `eero troubleshoot doctor`

Runs five checks against the network and shows each one's result:

| Check | `pass` | `warn` | `fail` | `info` |
|---|---|---|---|---|
| Network Status | Status contains "online" or "connected" | — | Any other status, or the read failed | — |
| Mesh Nodes | Every eero is online | Some eeros are online | No eero is online, or the read failed | — |
| Connected Devices | — | The device list couldn't be read | — | Number of connected devices |
| Diagnostics API | The diagnostics endpoint answered | The endpoint isn't available | — | — |
| Eero Plus | — | — | — | `Active`, `Not active`, or `Unknown` |

In table output, a summary line follows the table: `✓ All checks passed!`, `⚠ Some warnings
detected.`, or `⚠ Issues detected. Review the checks above.`. In `json`, `yaml`, and `text`
output, the payload has a `checks` list (`name`, `status`, `message`) and an `overall` field that
is `fail` when any check failed and `pass` otherwise.

When `overall` is `fail`, the command exits with code 1 after printing the results, in every
output format. Warnings alone exit with code 0. Errors from the API, including not being signed
in, are reported as check results, so they don't produce their usual exit codes.

```console title="Synopsis"
eero troubleshoot doctor [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero troubleshoot doctor
eero troubleshoot doctor --output json | jq -r '.data.overall'
```

### `eero troubleshoot ping`

A placeholder for pinging a host from the network. The Eero API has no ping, so the command prints
`Note: Direct ping functionality may not be available in Eero API` and the target (and the
`--from` eero, if given) to stdout, reads the network's diagnostics, and then shows a panel with
the target and a pointer to `eero troubleshoot doctor`. In `json`, `yaml`, and `text` output, it
renders the target, the `--from` value, a note that direct ping isn't available, and the
diagnostics data.

:::caution
The note lines are printed to stdout before the JSON or YAML document, so the output of
`--output json` isn't valid JSON on its own.
:::

```console title="Synopsis"
eero troubleshoot ping [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--target`, `-t` | text | — | The host name or IP address to ping. Required. It's only echoed back; nothing is sent to it. |
| `--from` | text | the gateway eero | The eero to ping from, by ID or name. It's only echoed back. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero troubleshoot ping --target 192.0.2.10
eero troubleshoot ping -t example.com --from "Living Room"
```

### `eero troubleshoot trace`

A placeholder for a traceroute from the network. The Eero API has no traceroute, so the command
prints `Note: Direct traceroute functionality may not be available in Eero API` and the target to
stdout, reads the network's diagnostics and routing, and then shows a panel with the target and a
pointer to [`eero network routing`](/commands/network/#eero-network-routing). In `json`, `yaml`,
and `text` output, it renders the target, the `--from` value, a note that direct traceroute isn't
available, and the routing data.

:::caution
As with `ping`, the note lines go to stdout before the JSON or YAML document.
:::

```console title="Synopsis"
eero troubleshoot trace [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--target`, `-t` | text | — | The host name or IP address to trace. Required. It's only echoed back; nothing is sent to it. |
| `--from` | text | the gateway eero | The eero to trace from, by ID or name. It's only echoed back. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero troubleshoot trace --target 2001:db8::1
```

## Output formats

`connectivity`, `doctor`, `ping`, and `trace` honor `--output`. `json`, `yaml`, and `text` render
the structured payload; `table` and `list` both show the human-readable panel or table. In `json`
and `yaml`, the data is wrapped in the standard envelope with these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero troubleshoot connectivity` | `eero.troubleshoot.connectivity/v1` |
| `eero troubleshoot doctor` | `eero.troubleshoot.doctor/v1` |
| `eero troubleshoot ping` | `eero.troubleshoot.ping/v1` |
| `eero troubleshoot trace` | `eero.troubleshoot.trace/v1` |

`eero troubleshoot diagnostics run` doesn't take a local `--output` option and ignores the global
one: it prints status messages to stderr and nothing to stdout. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, an unexpected or rate-limit error, or a `doctor` run with a failed check | All |
| `2` | Invalid usage, such as a missing `--target`, or a Click usage error | All |
| `3` | Not signed in or the session token expired | All except `doctor` |
| `4` | The API denied permission | All except `doctor` |
| `5` | The API reported that the network wasn't found | All except `doctor` |
| `6` | The API reported a conflict | All except `doctor` |
| `7` | The request timed out | All except `doctor` |
| `12` | The feature isn't available on this network | All except `doctor` |
| `13` | The API blocked this client version | All except `doctor` |
| `14` | Could not reach the Eero API | All except `doctor` |

See [Exit codes](/reference/exit-codes/) for the full list.
