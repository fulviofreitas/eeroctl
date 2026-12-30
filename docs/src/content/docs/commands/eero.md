---
title: "eero eero"
description: "Reference for eero eero: list and inspect the eero nodes in your mesh, reboot a node, power-cycle or configure its ports, set its location and PPPoE credentials, control its LED and Beacon nightlight, and check, schedule, or apply firmware updates."
sidebar:
  label: "eero"
---

The `eero eero` commands manage the eero nodes that make up your mesh (the first `eero` is the
program, the second is the command group). You can list and inspect nodes, see their connections
and support data, reboot a node, act on its Ethernet ports, set its location label and PPPoE
credentials, control its status LED and, on an eero Beacon, its nightlight, and manage firmware
updates for the whole network. For task-oriented walkthroughs, see [Eero nodes](/guides/eeros/).
For the clients connected to your nodes, see [`eero device`](/commands/device/); for
network-wide actions such as restarting every node, see [`eero network`](/commands/network/).

Every command that takes `EERO_IDENTIFIER` accepts a node ID, a serial number, or a name or
location label. A value made only of digits, or one that contains `/` (an API path or URL), is
first looked up as an ID; if the API reports it doesn't exist, or for any other value, the
command lists the network's eeros and uses the first one whose serial, name, or location matches
without regard to case. If nothing matches, it prints `Eero '...' not found` and the hint
`Try: eero eero list`, and exits with code 5.

Several commands on this page (`led`, `nightlight`, `pppoe set`, `updates show`, and
`updates check`) have no local `--network-id` option. To target a network other than your
preferred one, put the global option before the command path, for example
`eero --network-id YOUR-NETWORK-ID eero led show "Living Room"`.

:::danger[Restarts the mesh]
`eero eero updates apply` restarts every eero on the network to install the update. Before it asks
for confirmation, it prints the mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

`eero eero reboot`, `port`, `ports cycle`, `pppoe set`, and `updates hour set` ask a yes/no
question before they write. The LED, nightlight, and location writes are low-risk and don't
prompt. See [Confirmations and safety](/guides/safety/).

## Commands

| Command | Description |
|---|---|
| [`eero eero connections`](#eero-eero-connections) | Show the connections of one eero node. |
| [`eero eero led brightness`](#eero-eero-led-brightness) | Set a node's LED brightness from 0 to 100 percent. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led cycle`](#eero-eero-led-cycle) | Cycle a node's LED through a sequence of colors. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led off`](#eero-eero-led-off) | Turn a node's LED off. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led on`](#eero-eero-led-on) | Turn a node's LED on. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led show`](#eero-eero-led-show) | Show a node's LED state and brightness. |
| [`eero eero list`](#eero-eero-list) | List every eero node in the mesh. |
| [`eero eero location set`](#eero-eero-location-set) | Set a node's location label. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight brightness`](#eero-eero-nightlight-brightness) | Set an eero Beacon's nightlight brightness from 0 to 100 percent. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight off`](#eero-eero-nightlight-off) | Turn an eero Beacon's nightlight off. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight on`](#eero-eero-nightlight-on) | Turn an eero Beacon's nightlight on. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight override`](#eero-eero-nightlight-override) | Apply a one-time nightlight brightness override on an eero Beacon. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight schedule`](#eero-eero-nightlight-schedule) | Set or disable an eero Beacon's nightlight schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight show`](#eero-eero-nightlight-show) | Show an eero Beacon's nightlight settings. |
| [`eero eero port`](#eero-eero-port) | Apply an action, such as disabling data or PoE, to one Ethernet port of a node. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero ports cycle`](#eero-eero-ports-cycle) | Power-cycle all of a node's Ethernet ports, optionally rebooting the node. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero pppoe set`](#eero-eero-pppoe-set) | Set the PPPoE username and password a node uses. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero reboot`](#eero-eero-reboot) | Reboot one eero node. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero show`](#eero-eero-show) | Show the details of one eero node. |
| [`eero eero support`](#eero-eero-support) | Show a node's support data. |
| [`eero eero updates apply`](#eero-eero-updates-apply) | Install a pending firmware update on every node. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero updates check`](#eero-eero-updates-check) | Report whether a firmware update is available. |
| [`eero eero updates hour set`](#eero-eero-updates-hour-set) | Set the hour of day the network installs updates. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero updates show`](#eero-eero-updates-show) | Show the network's firmware update status. |

## Reference

### `eero eero connections`

Shows the connections of one eero node, as returned by the API. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml`
output the full payload.

```console title="Synopsis"
eero eero connections [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero eero connections "Living Room"
eero eero connections YOUR-EERO-ID --output json
```

### `eero eero led brightness`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets the brightness of a node's status LED. This is a low-risk write, so the command doesn't ask
for confirmation. It reads the current brightness first and skips the write when it already
matches (`Already configured as requested; no change made.`, exit code 0). Otherwise it sends the
change and prints `Write accepted.` with a hint to check the result with `eero eero led show`.
The global `--force` makes it write even when the value is unchanged.

```console title="Synopsis"
eero eero led brightness [OPTIONS] EERO_IDENTIFIER VALUE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |
| `VALUE` | integer (0–100) | Yes | The brightness, in percent. |

```bash
eero eero led brightness "Living Room" 40
```

### `eero eero led cycle`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Cycles a node's LED through a sequence of colors, for example to find a node in the house. This is
a low-risk write, so the command doesn't ask for confirmation, but it prints a note that the write
isn't verified against a live network. The node is addressed by its serial number; if the node
record has none, the command prints `No serial number available for '...'` and exits with code 1.
eeroctl splits `--colors` on commas and passes the colors, `--duration`, and `--time-per-color` to
the API without further validation. On success it prints `LED cycle started.`

```console title="Synopsis"
eero eero led cycle [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--colors` | text | — | Comma-separated list of colors, in the form the API expects. Required. |
| `--duration` | text | — | Total duration of the cycle, passed to the API as given. Required. |
| `--time-per-color` | text | — | Time spent on each color, passed to the API as given. Required. |

```bash
eero eero led cycle "Living Room" --colors red,green,blue --duration 30 --time-per-color 5
```

### `eero eero led off`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Turns a node's status LED off. The command doesn't prompt. It reads the current LED state first
and skips the write when the LED is already off (`Already configured as requested; no change
made.`, exit code 0); the global `--force` writes anyway. On success it prints `Write accepted.`
with a hint to check the result with `eero eero led show`.

```console title="Synopsis"
eero eero led off [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

```bash
eero eero led off "Living Room"
```

### `eero eero led on`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Turns a node's status LED on. The command doesn't prompt. It reads the current LED state first and
skips the write when the LED is already on (`Already configured as requested; no change made.`,
exit code 0); the global `--force` writes anyway. On success it prints `Write accepted.` with a
hint to check the result with `eero eero led show`.

```console title="Synopsis"
eero eero led on [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

```bash
eero eero led on YOUR-EERO-ID
```

### `eero eero led show`

Shows whether a node's status LED is on and its brightness in percent. This command has no local
`--output` option. With the global `--output json`, it prints the LED data in the standard
envelope; with `--output list`, it prints `key: value` lines. Every other format, including
`yaml` and `text`, shows the table panel.

```console title="Synopsis"
eero eero led show [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

```bash
eero eero led show "Living Room"
eero --output json eero led show "Living Room"
```

### `eero eero list`

Lists every eero node in the mesh with its ID, name, model, IP address, status, role (`Gateway`
for the node connected to your modem, `Leaf` for the others), and connection type. The name is
the node's name or, if it has none, its location label.

With `--output list`, each node is one line of fixed-width columns in the same order as the table.
With `json` or `yaml`, the data is a list of normalized node records. If the network has no eeros,
table output prints `No Eero devices found`, `json` and `yaml` print the envelope with an empty
`data` list, and `list` and `text` print nothing. All exit with code 0.

```console title="Synopsis"
eero eero list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero eero list
eero eero list --output json | jq -r '.data[].serial'
```

### `eero eero location set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets a node's location label, such as `Living Room` or `Office`, which eeroctl also accepts as an
`EERO_IDENTIFIER`. This is a low-risk write, so the command doesn't ask for confirmation. It
prints a note that the write isn't verified against a live network, doesn't compare the new label
with the current one, and on success prints `Location set to '...'`; if the API doesn't accept the
write, it prints `Failed to set location` and exits with code 1.

```console title="Synopsis"
eero eero location set [OPTIONS] EERO_IDENTIFIER LOCATION_NAME
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or current name or location label. |
| `LOCATION_NAME` | text | Yes | The new location label. Quote it if it contains spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | Accepted for consistency with other writes. This command never prompts and always writes, so the option has no effect. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero location set YOUR-EERO-ID "Office"
```

### `eero eero nightlight brightness`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets the nightlight brightness on an eero Beacon. This is a low-risk write, so the command doesn't
ask for confirmation; it prints a note that the write isn't verified against a live network. It
doesn't read the current brightness first. On a node without a nightlight, it prints
`Nightlight is only available on Eero Beacon devices` and exits with code 12. On success it
prints `Nightlight brightness set to ...%`.

```console title="Synopsis"
eero eero nightlight brightness [OPTIONS] EERO_IDENTIFIER VALUE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |
| `VALUE` | integer (0–100) | Yes | The brightness, in percent. |

```bash
eero eero nightlight brightness "Hallway" 30
```

### `eero eero nightlight off`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Turns the nightlight off on an eero Beacon. The command doesn't prompt and doesn't read the
current state first. It prints a note that the write isn't verified against a live network, then
`Nightlight turned off` on success. On a node without a nightlight, it exits with code 12.

```console title="Synopsis"
eero eero nightlight off [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |

```bash
eero eero nightlight off "Hallway"
```

### `eero eero nightlight on`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Turns the nightlight on on an eero Beacon. The command doesn't prompt and doesn't read the current
state first. It prints a note that the write isn't verified against a live network, then
`Nightlight turned on` on success. On a node without a nightlight, it exits with code 12.

```console title="Synopsis"
eero eero nightlight on [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |

```bash
eero eero nightlight on "Hallway"
```

### `eero eero nightlight override`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Applies a one-time brightness override to an eero Beacon's nightlight. Unlike
[`nightlight brightness`](#eero-eero-nightlight-brightness), which changes the stored setting,
this uses the API's dedicated override action. The command doesn't prompt; it prints a note that
the write isn't verified against a live network, and on success prints
`Nightlight override applied (...%)`. On a node without a nightlight, it exits with code 12.

```console title="Synopsis"
eero eero nightlight override [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--brightness` | integer (0–100) | — | The override brightness, in percent. Required. |

```bash
eero eero nightlight override "Hallway" --brightness 10
```

### `eero eero nightlight schedule`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets or disables an eero Beacon's nightlight schedule. Use exactly one of these forms:

- `--on HH:MM --off HH:MM`: turn the schedule on with these times. The two options must be used
  together.
- `--disable`: turn the schedule off.
- `--schedule-json`: send a schedule object you write yourself, unchanged, for settings the other
  forms don't cover. It must be a non-empty JSON object.

The exact schedule format the API expects hasn't been confirmed on a real Beacon, so check the
result with [`nightlight show`](#eero-eero-nightlight-show). Missing, conflicting, or invalid
options exit with code 2 before any API call. The command doesn't prompt; it prints a note that
the write isn't verified against a live network, and on success prints
`Nightlight schedule updated.` On a node without a nightlight, it exits with code 12.

```console title="Synopsis"
eero eero nightlight schedule [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--on` | text (`HH:MM`) | — | Time to turn the nightlight on. Requires `--off`. |
| `--off` | text (`HH:MM`) | — | Time to turn the nightlight off. Requires `--on`. |
| `--disable` | flag | — | Turn the schedule off. |
| `--schedule-json` | JSON object | — | A raw schedule object, sent to the API unchanged. |

```bash
eero eero nightlight schedule "Hallway" --on 20:00 --off 06:30
eero eero nightlight schedule "Hallway" --disable
eero eero nightlight schedule "Hallway" --schedule-json '{"enabled": true, "on": "21:00", "off": "07:00"}'
```

### `eero eero nightlight show`

Shows an eero Beacon's nightlight settings: whether it's on, its brightness, and, when a schedule
is active, the on and off times. On a node without a nightlight, it prints
`Nightlight is only available on Eero Beacon devices` and exits with code 12. This command has no
local `--output` option. With the global `--output json`, it prints the settings in the standard
envelope; with `--output list`, it prints `key: value` lines. Every other format, including
`yaml` and `text`, shows the table panel.

```console title="Synopsis"
eero eero nightlight show [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The Beacon's ID, serial number, or name or location label. |

```bash
eero eero nightlight show "Hallway"
```

### `eero eero port`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Applies one action to one Ethernet port of a node: turn data, PoE, the port itself, or port
security on or off, or restart the port's power. Disabling a port or its data drops the wired
clients behind it. The command finds the node, prints a note that this write isn't verified
against a live network, and asks a yes/no question that names the node and port. It doesn't read
the port's current state first. On success it prints `'ACTION' applied to port N`; if the API
doesn't accept the write, it prints `Failed to apply port action` and exits with code 1.

```console title="Synopsis"
eero eero port [OPTIONS] EERO_IDENTIFIER INTERFACE_NUMBER ACTION
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |
| `INTERFACE_NUMBER` | text | Yes | The port's interface number on that node. |
| `ACTION` | `ENABLE_DATA` \| `DISABLE_DATA` \| `ENABLE_POE` \| `DISABLE_POE` \| `ENABLE_PORT` \| `DISABLE_PORT` \| `RESTART_POWER` \| `ENABLE_PORT_SECURITY` \| `DISABLE_PORT_SECURITY` | Yes | The action to apply. Case-sensitive: use uppercase. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero port "Office" 2 DISABLE_POE
eero eero port YOUR-EERO-ID 1 RESTART_POWER --force
```

### `eero eero ports cycle`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Power-cycles every Ethernet port on a node, which drops its wired clients while the ports reset.
With `--reboot`, the node also reboots, and the confirmation question says so. The command prints
a note that this write isn't verified against a live network and asks a yes/no question that
names the node. On success it prints `Ports power-cycled on ...`.

```console title="Synopsis"
eero eero ports cycle [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--reboot` | flag | — | Also reboot the node after power-cycling its ports. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero ports cycle "Office"
eero eero ports cycle "Office" --reboot
```

### `eero eero pppoe set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the PPPoE username and password a node uses to authenticate with your ISP. The command asks a yes/no
question and prints a note that this write isn't verified against a live network. If you omit
`--password`, it then asks for the password twice, with hidden input, only after you confirm.
Under `--non-interactive`, `--password` is required: without it the command prints
`--password is required when --non-interactive is set` and exits with code 2, even with
`--force`. The command doesn't read the current credentials and never prints the password. On
success it prints `PPPoE configured.` The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

To avoid leaving the password in your shell history, omit `--password` and type it at the prompt.

```console title="Synopsis"
eero eero pppoe set [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--username` | text | — | The PPPoE username. Required. |
| `--password` | text | prompt | The PPPoE password. If omitted, you're prompted for it (hidden input, entered twice). Required with `--non-interactive`. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

This command has no local `--network-id` option; to target a specific network, put the global
option before the command path.

```bash
eero eero pppoe set "Living Room" --username you@example.com
eero --non-interactive eero pppoe set "Living Room" --username you@example.com --password "$PPPOE_PASSWORD" --force
```

### `eero eero reboot`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Reboots one eero node. Clients connected to that node lose their connection until it comes back.
The command finds the node, asks a yes/no question that names it, and sends the reboot. On success
it prints `Reboot initiated for ...`; if the API doesn't accept the request, it prints
`Failed to reboot ...` and exits with code 1. To restart every node at once, use
[`eero network reboot`](/commands/network/#eero-network-reboot).

```console title="Synopsis"
eero eero reboot [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero reboot "Office"
eero --non-interactive eero reboot YOUR-EERO-ID --force
```

The prompt names the node and defaults to no:

```console
$ eero eero reboot "Office"

Proceed with eero reboot (reboots this eero) on Office?
Continue [y/n] (n): y
Reboot initiated for Office
```

### `eero eero show`

Shows the details of one eero node, such as its model, serial number, firmware, IP address,
status, role, connection, Ethernet ports, Wi-Fi bands, LED, and performance data. With
`--output list`, it prints one `key: value` line per field (`-` for an empty value). With `json`
or `yaml`, the data is the normalized node record.

```console title="Synopsis"
eero eero show [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero eero show "Living Room"
eero eero show YOUR-EERO-ID --output yaml
```

### `eero eero support`

Shows a node's support data, as returned by the API. The data is looked up by the node's serial
number; if the node record has none, the command prints `Eero '...' has no serial number` and
exits with code 5. Some nodes have no support data: the command then prints
`Support data is unavailable for this eero.` (in `json` and `yaml`, `data` is `null`) and exits
with code 0, so code 5 always means the node itself wasn't found. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml`
output the full payload.

```console title="Synopsis"
eero eero support [OPTIONS] EERO_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_IDENTIFIER` | text | Yes | The node's ID, serial number, or name or location label. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero eero support "Living Room"
eero eero support "Living Room" --output json | jq '.data'
```

### `eero eero updates apply`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Installs the pending firmware update on the network, which restarts every eero node. The command
prints the mesh-restart warning and a note that this write isn't verified against a live network,
then asks you to type `REBOOT`. It doesn't check whether an update is pending; run
[`updates check`](#eero-eero-updates-check) first. On success it prints `Update applied.`; if the
API doesn't accept the request, it prints `Failed to apply update` and exits with code 1.

:::caution[Always writes]
The command doesn't check whether an update is pending. Running it again sends the request again and restarts the mesh again.
:::

```console title="Synopsis"
eero eero updates apply [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the typed confirmation (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero updates check && eero eero updates apply
eero --non-interactive eero updates apply --network-id YOUR-NETWORK-ID --force
```

An interactive run prints the warnings, then asks for the typed phrase (after the write, eeroctl
can also print a `note: unverified write ...` line on stderr):

```console
$ eero eero updates apply
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
This write has not been verified against a live network by the SDK; check the result with `eero eero updates show`.

⚠ Warning: You are about to eero updates apply (reboots every eero on the network) network.
This is a high-impact operation that may cause service disruption.

To confirm, type REBOOT and press Enter:
Confirmation: REBOOT
Update applied.
```

### `eero eero updates check`

Reports whether a firmware update is available for the network. In `table` and `list` output it
prints `Update available: ...` with the target firmware version, or `No updates available`. The
command exits with code 0 when the API call succeeds, whether or not an update is available.

With the global `--output json`, `yaml`, or `text`, it prints `has_update` (boolean) and
`target_firmware` (`null` when there's no update, or when the API doesn't send a version). JSON and
YAML use the schema `eero.eero.updates.check/v1`.

```console title="Synopsis"
eero eero updates check [OPTIONS]
```

```bash
eero eero updates check
eero --output json eero updates check
```

### `eero eero updates hour set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the hour of day when the network installs firmware updates, in the network's time zone. The
command asks a yes/no question and prints a note that this write isn't verified against a live
network. It then reads the current update hour and skips the write when it already matches
(`Already configured as requested; no change made.`, exit code 0). Otherwise it sends the change
and prints `Write accepted.` with a hint to check the result with `eero eero updates show`.

```console title="Synopsis"
eero eero updates hour set [OPTIONS] HOUR
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `HOUR` | integer (0–23) | Yes | The hour: `0` is midnight to 1 AM, `23` is 11 PM to midnight. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the hour is unchanged; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero eero updates hour set 3
```

### `eero eero updates show`

Shows the network's firmware update status: whether an update is available, the target firmware
version, and the preferred update hour when one is set. This command has no local `--output`
option. With the global `--output json`, it prints the update data in the standard envelope; with
`--output list`, it prints `key: value` lines. Every other format, including `yaml` and `text`,
shows the table panel.

```console title="Synopsis"
eero eero updates show [OPTIONS]
```

```bash
eero eero updates show
eero --output json eero updates show
```

## Output formats

These commands honor every `--output` format (`table`, `list`, `json`, `yaml`, `text`), given
either before the command path or after the command name:

| Command | `schema` |
|---|---|
| `eero eero list` | `eero.eero.list/v1` |
| `eero eero show` | `eero.eero.show/v1` |
| `eero eero connections` | `eero.eero.connections/v1` |
| `eero eero support` | `eero.eero.support/v1` |

`eero eero connections` and `eero eero support` show the API response as is: in `table`, `list`,
and `text`, values under sensitive-looking keys are replaced with `<redacted>`, while `json` and
`yaml` output the full payload.

These commands have no local `--output` option and honor only `json` and `list` from the global
one; `table`, `yaml`, and `text` all show the table panel:

| Command | `schema` (JSON only) |
|---|---|
| `eero eero led show` | `eero.eero.led.show/v1` |
| `eero eero nightlight show` | `eero.eero.nightlight.show/v1` |
| `eero eero updates show` | `eero.eero.updates.show/v1` |

Every write command on this page ignores `--output` and prints
status messages only. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "support data is unavailable" and "already configured; no change made" (never for `updates apply`, which always writes) | All |
| `1` | The API didn't accept the write, the node has no serial number (`led cycle`), or an unexpected or rate-limit error | All |
| `2` | Invalid usage: a value out of range, an invalid `ACTION`, missing or conflicting `nightlight schedule` options, invalid `--schedule-json`, `pppoe set` without `--password` under `--non-interactive`, an identifier the API rejects, a `********` password, or a Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | No node matches `EERO_IDENTIFIER`, or the node has no serial number (`support`) | All except `list`, `updates show`, `updates check`, `updates apply`, and `updates hour set` |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `port`, `ports cycle`, `pppoe set`, `reboot`, `updates apply`, `updates hour set` |
| `12` | The feature isn't available; for the `nightlight` commands, the node isn't an eero Beacon | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
