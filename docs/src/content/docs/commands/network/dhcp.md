---
title: "eero network dhcp"
description: "Reference for eero network dhcp: show DHCP, lease, and connection settings, list reservations and leases, create, update, and delete reservations, change the DHCP mode and lease range, switch between NAT and bridge mode, and toggle NAT port randomization."
sidebar:
  label: "dhcp"
---

The `eero network dhcp` commands read and change how the network hands out IP addresses: the DHCP
mode and custom lease range, DHCP reservations (fixed addresses for specific devices), the
connection mode (NAT or bridge), and NAT port randomization. For task-oriented walkthroughs, see
[Network settings](/guides/network-settings/). To see which addresses your devices hold, you can
also use [`eero device`](/commands/device/). Port forwards tied to a reservation are managed with
[`eero network forwards`](/commands/network/forwards/).

:::danger[Restarts the mesh]
`eero network dhcp set`, `eero network dhcp connection-mode set`, and
`eero network dhcp nat-randomization enable|disable` restart every eero on the network when the
change applies. Before it asks for confirmation, each of these commands prints the mesh-restart
warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

The reservation writes (`eero network dhcp reservation create|update|delete`) don't restart the
mesh. They ask a yes/no question instead.

## Commands

| Command | Description |
|---|---|
| [`eero network dhcp connection-mode set`](#eero-network-dhcp-connection-mode-set) | Set the connection mode to `BRIDGE` or `NAT`. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp leases`](#eero-network-dhcp-leases) | List the devices that currently hold an IP address.  |
| [`eero network dhcp nat-randomization disable`](#eero-network-dhcp-nat-randomization-disable) | Turn off NAT port randomization. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp nat-randomization enable`](#eero-network-dhcp-nat-randomization-enable) | Turn on NAT port randomization. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation create`](#eero-network-dhcp-reservation-create) | Create a DHCP reservation from a JSON object. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation delete`](#eero-network-dhcp-reservation-delete) | Delete a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation update`](#eero-network-dhcp-reservation-update) | Update a DHCP reservation from a JSON object. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservations`](#eero-network-dhcp-reservations) | List DHCP reservations.  |
| [`eero network dhcp set`](#eero-network-dhcp-set) | Change the DHCP mode or the custom lease range. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp show`](#eero-network-dhcp-show) | Show DHCP, lease, connection, IP, and WAN-type settings.  |

## Reference

### `eero network dhcp connection-mode set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the network's connection mode. In `NAT` mode the eeros route traffic and run DHCP; in
`BRIDGE` mode they pass traffic through to another router, which handles addressing. The command
prints the mesh-restart warning, asks you to type `REBOOT`, and then sends the change. It doesn't
check the current mode first, so a confirmed run always writes and restarts the mesh. On success it
prints `Connection mode set to 'MODE'.` and suggests checking the result with
`eero network show`; if the change fails, it exits with code 1.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dhcp connection-mode set [OPTIONS] {BRIDGE|NAT}
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `MODE` | `BRIDGE` \| `NAT` | Yes | The connection mode to set. Uppercase only. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp connection-mode set BRIDGE
eero network dhcp connection-mode set NAT --network-id YOUR-NETWORK-ID
```

### `eero network dhcp leases`

Lists the devices that currently hold an IP address on the network, built from the device list:
IP address, MAC address, hostname, and name. Devices without an IP address are left out. The
default output is a `DHCP Leases` table. `--output json` prints the same fields as a list in the
standard envelope; every other format prints the table.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network dhcp leases [OPTIONS]
```

```bash
eero network dhcp leases
eero --output json network dhcp leases | jq -r '.data[] | "\(.ip) \(.mac)"'
```

### `eero network dhcp nat-randomization disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off NAT port randomization. The command prints the mesh-restart warning, asks you to type
`REBOOT`, and then sends the change. It doesn't check the current setting first, so a confirmed run
always writes and restarts the mesh. On success it prints `NAT port randomization disabled.` and
suggests checking the result with `eero network show`; if the change fails, it exits with code 1.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dhcp nat-randomization disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp nat-randomization disable
```

### `eero network dhcp nat-randomization enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on NAT port randomization. It works like
[`nat-randomization disable`](#eero-network-dhcp-nat-randomization-disable): it prints the
mesh-restart warning, asks you to type `REBOOT`, always writes, and on success prints
`NAT port randomization enabled.`

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dhcp nat-randomization enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp nat-randomization enable
eero --non-interactive network dhcp nat-randomization enable --force
```

### `eero network dhcp reservation create`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Creates a DHCP reservation. The reservation's fields aren't documented by the Eero API, so you pass
the object the API expects, as JSON, with `--config-json`; eeroctl sends it unchanged. The value
must be a non-empty JSON object; anything else exits with code 2 before any prompt. The command
then asks a yes/no question and sends the reservation. On success it prints
`DHCP reservation created.` and suggests checking the result with `eero network dhcp reservations`.

```console title="Synopsis"
eero network dhcp reservation create [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | The reservation definition, for example a MAC address and an IP address. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp reservation create \
  --config-json '{"mac": "00:00:5e:00:53:01", "ip": "192.0.2.10"}'
```

### `eero network dhcp reservation delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes a DHCP reservation. Use `--delete-forwards` to also delete the port forwards tied to the
reservation, or `--keep-forwards` to keep them; without either, the API's default applies. The
command asks a yes/no question that names the reservation ID, then sends the delete. On success it
prints `DHCP reservation deleted.`

```console title="Synopsis"
eero network dhcp reservation delete [OPTIONS] RESERVATION_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `RESERVATION_ID` | text | Yes | The ID of the reservation to delete. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--delete-forwards` / `--keep-forwards` | flag | API default | Also delete, or explicitly keep, the port forwards tied to this reservation. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp reservation delete YOUR-RESERVATION-ID --delete-forwards
```

### `eero network dhcp reservation update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Updates a DHCP reservation with the fields you pass as a JSON object in `--config-json`. The value
must be a non-empty JSON object; anything else exits with code 2 before any prompt. The command
asks a yes/no question that names the reservation ID, then sends the change. On success it prints
`DHCP reservation updated.` and suggests checking the result with `eero network dhcp reservations`.

```console title="Synopsis"
eero network dhcp reservation update [OPTIONS] RESERVATION_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `RESERVATION_ID` | text | Yes | The ID of the reservation to update. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | The fields to change. At least one field. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp reservation update YOUR-RESERVATION-ID --config-json '{"ip": "192.0.2.20"}'
```

### `eero network dhcp reservations`

Lists the DHCP reservations on the network. The default output is a `DHCP Reservations` table with
the columns MAC, IP, and Description; if there are none, it prints `No DHCP reservations configured`
and exits with code 0. `--output json` and `yaml` print the reservations in the standard envelope,
with an empty `data` list if there are none. With no reservations, `text` prints nothing. Otherwise,
every other format prints the table.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network dhcp reservations [OPTIONS]
```

```bash
eero network dhcp reservations
eero --output json network dhcp reservations
```

### `eero network dhcp set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes the DHCP mode, the custom lease range, or both. Pass at least one of `--mode`, a range
option (`--start-ip`, `--end-ip`, `--subnet-ip`, `--subnet-mask`), or `--config-json`; with none,
the command exits with code 2. The range options you pass are sent together as the custom range;
`--config-json` sends a raw custom range object for settings the range options don't cover, and
must be a non-empty JSON object. eeroctl doesn't validate the addresses; the API does.

The command prints the mesh-restart warning, asks you to type `REBOOT`, and then sends the change.
It doesn't compare against the current settings, so a confirmed run always writes and restarts the
mesh. On success it prints `DHCP settings applied.` and suggests checking the result with
`eero network show`; if the change fails, it exits with code 1.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dhcp set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--mode` | `automatic` \| `manual` | unchanged | The DHCP mode. |
| `--start-ip` | IPv4 address | — | First address of the custom lease range. |
| `--end-ip` | IPv4 address | — | Last address of the custom lease range. |
| `--subnet-ip` | IPv4 address | — | The custom subnet address. |
| `--subnet-mask` | IPv4 netmask | — | The custom subnet mask. |
| `--config-json` | JSON object | — | A raw custom range object, sent as-is, for shapes the range options don't cover. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dhcp set --mode manual \
  --subnet-ip 192.0.2.0 --subnet-mask 255.255.255.0 \
  --start-ip 192.0.2.100 --end-ip 192.0.2.200
eero network dhcp set --mode automatic
```

### `eero network dhcp show`

Shows the network's DHCP-related settings, read from the network record: `dhcp`, `lease`,
`connection`, `ip_settings`, and `wan_type`, each as the API returns it (empty when the API doesn't
return it). In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced
with `<redacted>`. In `json` and `yaml` output, passwords, tokens, and secrets are masked
(`********` when set, `null` when unset) and the rest of the payload is unredacted.

```console title="Synopsis"
eero network dhcp show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network dhcp show
eero network dhcp show --output yaml
```

## Output formats

`eero network dhcp show` honors `--output` (`table`, `list`, `json`, `yaml`, `text`).
`eero network dhcp reservations` honors `json` and `yaml`, and `eero network dhcp leases` honors
only `json`, both through the global option before the command path; every other format prints the
table. The exception is an empty `reservations` result, where `text` prints nothing.

| Command | `schema` |
|---|---|
| `eero network dhcp show` | `eero.network.dhcp.show/v1` |
| `eero network dhcp reservations` | `eero.network.dhcp.reservations/v1` |
| `eero network dhcp leases` | `eero.network.dhcp.leases/v1` |

The write commands (`set`, `connection-mode set`, `nat-randomization enable|disable`, and
`reservation create|update|delete`) print status messages to stderr and ignore `--output`. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: invalid or empty `--config-json`, no setting passed to `set`, an invalid `MODE`, or a Click usage error | All; the value checks apply to `set`, `connection-mode set`, `reservation create`, and `reservation update` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown reservation ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `set`, `connection-mode set`, `nat-randomization enable`, `nat-randomization disable`, `reservation create`, `reservation update`, `reservation delete` |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
