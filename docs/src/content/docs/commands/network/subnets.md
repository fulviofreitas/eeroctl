---
title: "eero network subnets"
description: "Reference for eero network subnets: show and replace the network's subnet configuration, delete a subnet, and read or set per-subnet content filters by passing the raw JSON the Eero API expects."
sidebar:
  label: "subnets"
---

The `eero network subnets` commands read and change the network's subnet configuration and the
content filters attached to subnets. The API doesn't document the shape of these objects, so the
write commands take the payload as raw JSON (`--config-json`) and forward it unchanged. Read the
current configuration with [`eero network subnets show`](#eero-network-subnets-show) first and
base your payload on it. For related settings, see [Network settings](/guides/network-settings/);
for DHCP ranges and reservations, see [`eero network dhcp`](/commands/network/dhcp/).

:::danger[Restarts the mesh]
`eero network subnets set` and `eero network subnets delete` restart every eero on the network
when the change applies. Before it asks for confirmation, each of these commands prints the
mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

`eero network subnets filters set` doesn't restart the mesh. It asks a yes/no question instead.

## Commands

| Command | Description |
|---|---|
| [`eero network subnets delete`](#eero-network-subnets-delete) | Delete the configuration of one subnet type. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets filters set`](#eero-network-subnets-filters-set) | Set subnet content filters from a raw JSON payload. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets filters show`](#eero-network-subnets-filters-show) | Show the content filters for one subnet. |
| [`eero network subnets set`](#eero-network-subnets-set) | Replace the subnet configuration from a raw JSON payload. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets show`](#eero-network-subnets-show) | Show the network's subnet configuration. |

## Reference

### `eero network subnets delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes the configuration of one subnet type. The command prints the mesh-restart warning and a
note that the write isn't verified, asks you to type `REBOOT` (skipped with `--force`), and then
sends the delete. It doesn't check first whether the subnet exists. On success it prints
`Subnet deleted.`; otherwise `Failed to delete subnet` and exits with code 1. Messages go to stderr.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network subnets delete [OPTIONS] SUBNET_TYPE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `SUBNET_TYPE` | text | Yes | The subnet type to delete: the `subnet_type` value shown by `eero network subnets show`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network subnets delete guest
```

### `eero network subnets filters set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets content filters for one or more subnets. The API endpoint is network-wide, not per subnet:
the subnet the filters apply to must be named inside the `--config-json` payload itself, typically
in its `subnets` field next to `content_filters`. `SUBNET_ID` is used only in the prompt and in the
suggested verification command.

The command checks that `--config-json` is a non-empty JSON object (exit code 2 otherwise, before
any prompt), prints a note that the write isn't verified, asks a yes/no question (skipped with
`--force`), and sends the payload unchanged. On success it prints `Subnet content filters set.`
and suggests `eero network subnets filters show SUBNET_ID` to check the result.

```console title="Synopsis"
eero network subnets filters set [OPTIONS] SUBNET_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `SUBNET_ID` | text | Yes | The subnet's ID, as shown by `eero network subnets show`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | Required. The content-filter payload, forwarded to the API unchanged. Must be a non-empty JSON object. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network subnets filters show YOUR-SUBNET-ID --output json > filters.json
# Edit filters.json, then:
eero network subnets filters set YOUR-SUBNET-ID --config-json "$(jq -c .data filters.json)"
```

### `eero network subnets filters show`

Shows the content filters for one subnet, as returned by the API. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml`
output the full payload. An unknown subnet ID exits with code 5.

```console title="Synopsis"
eero network subnets filters show [OPTIONS] SUBNET_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `SUBNET_ID` | text | Yes | The subnet's ID, as shown by `eero network subnets show`. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network subnets filters show YOUR-SUBNET-ID
```

### `eero network subnets set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Replaces the subnet configuration with the JSON object you pass. The command checks that
`--config-json` is a non-empty JSON object (exit code 2 otherwise, before any prompt), prints the
mesh-restart warning and a note that the write isn't verified, asks you to type `REBOOT` (skipped
with `--force`), and sends the payload unchanged. It doesn't compare against the current
configuration, so every confirmed run writes and restarts the mesh. On success it prints
`Subnet configuration set.` and suggests `eero network subnets show` to check the result.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network subnets set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | Required. The subnet configuration, forwarded to the API unchanged. Must be a non-empty JSON object. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network subnets show --output json > subnets.json
# Edit subnets.json, then:
eero network subnets set --config-json "$(jq -c .data subnets.json)"
```

:::caution[Replace masked passwords]
`subnets show` masks passwords, tokens, and secrets as `********`. Before you send saved output back with `subnets set`,
replace each masked value with the real password. `subnets set` rejects a password field that is
exactly `********` with exit code 2, before it asks for confirmation or sends any request.
:::

### `eero network subnets show`

Shows the network's subnet configuration, as returned by the API. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`. In `json` and `yaml`
output, passwords, tokens, and secrets are masked (`********` when set, `null` when unset) and the rest of the payload is
unredacted.

```console title="Synopsis"
eero network subnets show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network subnets show
eero network subnets show --output json
```

## Output formats

`eero network subnets show` and `eero network subnets filters show` honor `--output` (`table`,
`list`, `json`, `yaml`, `text`):

| Command | `schema` |
|---|---|
| `eero network subnets show` | `eero.network.subnets.show/v1` |
| `eero network subnets filters show` | `eero.network.subnets.filters.show/v1` |

The write commands (`set`, `delete`, `filters set`) don't take a local `--output` option and ignore
the global one: they print status messages to stderr. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `--config-json` isn't valid JSON or isn't a non-empty object, a required option is missing, or another Click usage error | All; the JSON checks apply to `set` and `filters set` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown subnet ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `set`, `delete`, `filters set` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
