---
title: "eero network"
description: "Reference for the direct eero network commands: list your networks, pick a preferred network, show network details and Eero Plus status, rename or restart the network, and read events, scans, channel utilization, permissions, routing, OUI checks, and transfer statistics."
sidebar:
  label: "network"
  order: 0
---

The `eero network` group manages a whole network. This page covers the commands that sit directly
under `eero network`: finding your networks and choosing which one other commands act on, reading
network-wide details and telemetry, renaming the network, and restarting the mesh. Settings that
have their own subgroup, such as [`eero network dns`](/commands/network/dns/),
[`eero network dhcp`](/commands/network/dhcp/), or
[`eero network forwards`](/commands/network/forwards/), have their own pages in this section.
For task-oriented walkthroughs, see [Networks](/guides/networks/) and
[Network settings](/guides/network-settings/).

Most commands act on your preferred network (set with
[`eero network use`](#eero-network-use)) unless you pass `--network-id`. Commands without a local
`--network-id` option take the [global option](/configure/global-options/) before the command path,
for example `eero --network-id YOUR-NETWORK-ID network routing`.

:::danger[Restarts the mesh]
`eero network reboot` restarts every eero on the network. Before it asks for confirmation, it
prints the mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

## Commands

| Command | Description |
|---|---|
| [`eero network channels`](#eero-network-channels) | Show Wi-Fi channel utilization for a time window.  |
| [`eero network events`](#eero-network-events) | Show recent app events for the network, one page at a time.  |
| [`eero network list`](#eero-network-list) | List the networks you own and the networks you administer.  |
| [`eero network ouicheck`](#eero-network-ouicheck) | Run an OUI check for one eero.  |
| [`eero network permissions`](#eero-network-permissions) | Show your role and per-capability permissions on the network.  |
| [`eero network premium`](#eero-network-premium) | Show whether Eero Plus is active on the network.  |
| [`eero network reboot`](#eero-network-reboot) | Restart every eero on the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network rename`](#eero-network-rename) | Rename the network (change its SSID). <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network routing`](#eero-network-routing) | Show the network's routing information.  |
| [`eero network scan`](#eero-network-scan) | Show the latest channel and neighbor scan.  |
| [`eero network show`](#eero-network-show) | Show details for the network.  |
| [`eero network transfer`](#eero-network-transfer) | Show transfer statistics for the network or one device.  |
| [`eero network use`](#eero-network-use) | Save a network as the preferred network for later commands.  |

## Reference

### `eero network channels`

Shows Wi-Fi channel utilization for the time window between `--start` and `--end`. Both are
required and must be ISO-8601 UTC timestamps with a trailing `Z`; a malformed value, or a `--start`
that isn't before `--end`, exits with code 2 before any API call. You can narrow the result to one
band or one eero and choose the sample size and busy threshold.

The response is shown as the API returns it. In `table`, `list`, and `text` output, values under
sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network channels [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | — | Start of the window, for example `2026-09-21T00:00:00Z`. Required. |
| `--end` | ISO-8601 UTC timestamp | — | End of the window, for example `2026-09-22T00:00:00Z`. Required. |
| `--band` | `band_2_4GHz` \| `band_5GHz_low` \| `band_5GHz_high` \| `band_5GHz_full` \| `band_6GHz` | all bands | Restrict the result to one Wi-Fi band. |
| `--eero` | integer | all eeros | Restrict the result to one eero, by its numeric ID (the `ID` column of `eero eero list`). |
| `--granularity` | integer (≥ 1) | API default | Minutes per sample. |
| `--busy-threshold` | integer (≥ 1) | API default | Utilization percentage above which a channel counts as busy. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network channels --start 2026-09-21T00:00:00Z --end 2026-09-22T00:00:00Z
# 1234567 stands in for your eero's numeric ID
eero network channels --start 2026-09-21T00:00:00Z --end 2026-09-21T06:00:00Z \
  --band band_5GHz_full --eero 1234567 --granularity 15 --output json
```

`--eero` takes a number, so `1234567` above is only a placeholder: replace it with your eero's
numeric ID, shown in the `ID` column of [`eero eero list`](/commands/eero/#eero-eero-list).

### `eero network events`

Shows recent app events for the network: the activity log the eero app displays. Results come one
page at a time. When the response carries a cursor for the next page, `json` and `yaml` output add
it to the envelope as `meta.next_cursor`, and `table`, `list`, and `text` output print a
`next_cursor: ...` line after the events. Pass that value to `--cursor` to fetch the next page.

The events are shown as the API returns them. In `table`, `list`, and `text` output, values under
sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network events [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--page-size` | integer (≥ 1) | API default | Number of events per page. |
| `--cursor` | text | — | The `next_cursor` value from a previous page; fetches the page after it. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network events --page-size 20
# Fetch the following page
cursor=$(eero network events --page-size 20 --output json | jq -r '.meta.next_cursor')
eero network events --page-size 20 --cursor "$cursor"
```

### `eero network list`

Lists the networks you own, followed by the networks you administer through eero Multi-Admin. The
first network listed is the one commands use when you haven't set a preferred network. For each
network, the command fetches its details to show the ID, name, status, public IP address, and ISP;
if a detail request fails, that network shows the fewer fields the list itself returned.

The default table has the columns ID, Name, Status, Public IP, and ISP. `list` output prints one
line per network with the same fields. If you have no networks, the command prints
`No networks found` in table output; `json` and `yaml` print the envelope with an empty `data`
list, and `list` and `text` print nothing. All exit with code 0.

```console title="Synopsis"
eero network list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` after the command name.

```bash
eero network list
eero network list --output json | jq -r '.data[].id'
```

### `eero network ouicheck`

Runs an OUI check for one eero. The command first resolves `EERO_IDENTIFIER` to an eero on the
network, then sends that eero's serial number and firmware version to the OUI-check endpoint and
shows the result as the API returns it. If no eero matches, it prints
`Eero 'NAME' not found` with a hint to run `eero eero list`, and exits with code 5. It also exits
with code 5 if the matched eero has no serial number or firmware version.

In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with
`<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network ouicheck [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The eero's numeric ID, serial number, or name or location (case-insensitive). See [`eero eero`](/commands/eero/). |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network ouicheck "Living Room"
eero network ouicheck YOUR-EERO-ID --output json
```

### `eero network permissions`

Shows your role on the network and, for each capability, whether you're allowed to use it. Run it
to find out why another command fails with a permission error (exit code 4). The default table
output shows a `Permissions` panel with your role and a `Capabilities` table with one row per
capability; other formats show the response as the API returns it, with sensitive-looking values
redacted in `list` and `text`.

```console title="Synopsis"
eero network permissions [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network permissions
eero network permissions --output yaml
```

### `eero network premium`

Shows whether Eero Plus is active on the network and, when the API returns them, the plan and the
expiry date. The subscription counts as active when the API reports it active or reports an
active subscription.

The default output is a `Premium Status` panel, which `list` also prints. `--output json`, `yaml`, and
`text` print the API's response, which is the full network record, plus an `is_active` field. Any
passwords, tokens, and secrets in it are masked, and `text` also redacts other sensitive-looking
values, such as email addresses.

```console title="Synopsis"
eero network premium [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network premium
eero network premium --output json | jq '.data.is_active'
```

### `eero network reboot`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Restarts every eero on the network. Wi-Fi and internet go down network-wide while the mesh
restarts. The command prints the mesh-restart warning, asks you to type `REBOOT`, and then sends
the request. There is no state to compare, so every confirmed run restarts the mesh. On success it
prints `Network reboot initiated.`; if the request fails, it prints `Failed to reboot network`
and exits with code 1. To restart a single eero instead, use
[`eero eero reboot`](/commands/eero/#eero-eero-reboot).

:::caution[Always restarts]
There is nothing to compare, so every confirmed run restarts the mesh. Running it again restarts the mesh again.
:::

```console title="Synopsis"
eero network reboot [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network reboot
eero --non-interactive network reboot --network-id YOUR-NETWORK-ID --force
```

### `eero network rename`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Renames the network, which changes its Wi-Fi name (SSID). Connected devices disconnect and must
reconnect to the new name. The command asks a yes/no question that names the new name, then sends
the change; it doesn't check whether the network already has that name. On success it prints
`Network renamed to 'NAME'` and a note that a network restart may be required. If the API
doesn't confirm the change, it prints `Failed to rename network` and exits with code 1.

```console title="Synopsis"
eero network rename [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | — | The new network name (SSID). Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network rename --name "Home Wi-Fi"
```

### `eero network routing`

Shows the network's routing information as the API returns it. The default output is a
`Routing Information` panel containing the response as indented JSON. `--output json` and `yaml`
print the standard envelope, and `list` and `text` print `key: value` lines.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network routing [OPTIONS]
```

```bash
eero network routing
eero --output json --network-id YOUR-NETWORK-ID network routing
```

### `eero network scan`

Shows the latest channel and neighbor scan for the network: the channels nearby networks use, as
the API returns them. In `table`, `list`, and `text` output, values under sensitive-looking keys
are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network scan [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network scan
eero network scan --output json
```

### `eero network show`

Shows details for the network. The default table output prints a set of panels: basic details,
health (when reported), connection, location (when reported), DHCP, DNS, settings, and the latest
speed test (when available). `list` output prints the same curated fields as `key: value` lines.
`json`, `yaml`, and `text` output the full normalized network record. Passwords, tokens, and secrets are masked in every
format: `********` when set, and `null` in `json` and `yaml` when unset.

:::caution
The `json`, `yaml`, and `text` output include every field of the normalized network record, which
can contain identifying data. Don't paste that output into public places. For DNS details only, use
[`eero network dns show`](/commands/network/dns/#eero-network-dns-show).
:::

```console title="Synopsis"
eero network show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network show
eero network show --network-id YOUR-NETWORK-ID --output json | jq '.data.status'
```

### `eero network transfer`

Shows data-transfer statistics for the whole network, or for one device with `--device`, as the
API returns them. In `table`, `list`, and `text` output, values under sensitive-looking keys are
replaced with `<redacted>`; `json` and `yaml` output the full payload. For usage over a time
window, see [`eero network usage`](/commands/network/usage/).

```console title="Synopsis"
eero network transfer [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--device` | text | whole network | Restrict the statistics to one device, by its device ID (not a name or MAC address). |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network transfer
eero network transfer --device YOUR-DEVICE-ID --output json
```

### `eero network use`

Saves `NETWORK_ID` as your preferred network in `config.json`, so later commands act on it when
you don't pass `--network-id`. The command first fetches the network to confirm
it exists, then saves the ID and prints `Preferred network set to 'NAME' (NETWORK_ID)`. If the check
fails, nothing is saved, your previous preference stays, and the command exits with the
[exit code](#exit-codes) for the error, such as 3 when you aren't signed in or 5 when the network
isn't found. An empty `NETWORK_ID` exits with code 2. Run [`eero network list`](#eero-network-list) to find network IDs.

```console title="Synopsis"
eero network use [OPTIONS] NETWORK_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `NETWORK_ID` | text | Yes | The ID of the network to make the default, as shown by `eero network list`. |

```bash
eero network use YOUR-NETWORK-ID
```

## Output formats

These commands honor `--output` (`table`, `list`, `json`, `yaml`, `text`) and use these `schema`
identifiers in `json` and `yaml`:

| Command | `schema` |
|---|---|
| `eero network channels` | `eero.network.channels/v1` |
| `eero network events` | `eero.network.events/v1` |
| `eero network list` | `eero.network.list/v1` |
| `eero network ouicheck` | `eero.network.ouicheck/v1` |
| `eero network permissions` | `eero.network.permissions/v1` |
| `eero network scan` | `eero.network.scan/v1` |
| `eero network show` | `eero.network.show/v1` |
| `eero network transfer` | `eero.network.transfer/v1` |

Partial support:

- `eero network premium` honors `json`, `yaml` (`schema` `eero.network.premium/v1`), and `text`; `list`
  prints the table panel.
- `eero network routing` honors every format (`schema` `eero.network.routing.show/v1`). It has no
  local `--output`, so pass the global option before the command path.

`eero network reboot`, `eero network rename`, and `eero network use` print status messages only and
ignore `--output`. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, `use` got a network in an unexpected shape, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: a malformed or inverted `--start`/`--end` window, an out-of-range number, a missing `--name`, an identifier the API rejects, an empty `NETWORK_ID`, or a Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found: an unknown network, or for `ouicheck`, no matching eero or no serial number or firmware version | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `reboot`, `rename` |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
