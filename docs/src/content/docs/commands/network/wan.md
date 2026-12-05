---
title: "eero network wan"
description: "Reference for eero network wan: show the multi-static-IP configuration and replace the multi-static-IP or secondary WAN configuration by passing the raw JSON the Eero API expects. Both writes restart the mesh."
sidebar:
  label: "wan"
---

The `eero network wan` commands manage the network's WAN (internet-side) configuration beyond the
basics: multiple static IP addresses from your ISP and a secondary WAN connection. The API doesn't
document the shape of these objects, so the write commands take the payload as raw JSON
(`--config-json`) and forward it unchanged. For related settings, see
[Network settings](/guides/network-settings/). For PPPoE on the gateway eero, see
[`eero eero`](/commands/eero/).

:::danger[Restarts the mesh]
`eero network wan multistaticip set` and `eero network wan secondary set` restart every eero on the
network when the change applies. Before it asks for confirmation, each of these commands prints the
mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
A wrong WAN configuration can leave the network without internet access after the restart. See
[Network settings](/guides/network-settings/) and [Confirmations and safety](/guides/safety/).
:::

## Commands

| Command | Description |
|---|---|
| [`eero network wan multistaticip set`](#eero-network-wan-multistaticip-set) | Replace the multi-static-IP configuration from a raw JSON payload. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network wan multistaticip show`](#eero-network-wan-multistaticip-show) | Show the multi-static-IP configuration, or report that it isn't configured. |
| [`eero network wan secondary set`](#eero-network-wan-secondary-set) | Replace the secondary WAN configuration from a raw JSON payload. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network wan multistaticip set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Replaces the multi-static-IP configuration with the JSON object you pass. The command checks that
`--config-json` is a non-empty JSON object (exit code 2 otherwise, before any prompt), prints the
mesh-restart warning and a note that the write isn't verified, asks you to type `REBOOT` (skipped
with `--force`), and sends the payload unchanged. It doesn't compare against the current
configuration, so every confirmed run writes and restarts the mesh. On success it prints
`Multi-static-IP configuration set.` and suggests `eero network wan multistaticip show` to check the
result; otherwise it prints `Failed to set multi-static-IP configuration` and exits with code 1.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network wan multistaticip set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | Required. The multi-static-IP configuration, forwarded to the API unchanged. Must be a non-empty JSON object. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network wan multistaticip show --output json > multistaticip.json
# Edit multistaticip.json, then:
eero network wan multistaticip set --config-json "$(jq -c .data multistaticip.json)"
```

### `eero network wan multistaticip show`

Shows the multi-static-IP configuration, as returned by the API. If the network doesn't have this
feature, the command prints `Multi-static IP is not configured on this network.` and exits with
code 0; in `json` and `yaml` output, `data` is `null`. A wrong network ID still exits with code 5.

In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with
`<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network wan multistaticip show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network wan multistaticip show
eero network wan multistaticip show --output json | jq '.data'
```

### `eero network wan secondary set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Replaces the secondary WAN configuration with the JSON object you pass. It behaves like
[`multistaticip set`](#eero-network-wan-multistaticip-set): the payload is checked to be a
non-empty JSON object, the mesh-restart warning and the unverified-write note are printed, you type
`REBOOT` (or pass `--force`), and the payload is sent unchanged. On success it prints
`Secondary WAN configuration set.` and suggests `eero network show` to check the result. There is no
dedicated read command for the secondary WAN configuration.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network wan secondary set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | Required. The secondary WAN configuration, forwarded to the API unchanged. Must be a non-empty JSON object. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network wan secondary set --config-json "$(cat secondary-wan.json)"
eero --non-interactive network wan secondary set --config-json "$(cat secondary-wan.json)" --force
```

## Output formats

`eero network wan multistaticip show` honors `--output` (`table`, `list`, `json`, `yaml`, `text`)
and uses the `schema` identifier `eero.network.wan.multistaticip.show/v1`. The write commands
(`multistaticip set`, `secondary set`) don't take a local `--output` option and ignore the global
one: they print status messages to stderr. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "not configured" for `multistaticip show` | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `--config-json` isn't valid JSON or isn't a non-empty object, `--config-json` missing, or another Click usage error | All; the JSON checks apply to the `set` commands |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `multistaticip set`, `secondary set` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
