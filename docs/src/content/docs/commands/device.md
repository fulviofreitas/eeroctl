---
title: "eero device"
description: "Reference for eero device: list and inspect the clients connected to your network, rename them, set their device type, block or pause their internet access, read their labels, and allow or deny secondary WAN access."
sidebar:
  label: "device"
---

The `eero device` commands work with the clients on your network: phones, laptops, TVs, and
anything else that connects to an eero. You can list and inspect devices, rename them, change their
device type, block or pause them, read their labels, and control their access to a secondary WAN.
For task-oriented walkthroughs, see [Devices](/guides/devices/). To pause or filter a group of
devices together, use [`eero profile`](/commands/profile/); for the eero nodes themselves, see
[`eero eero`](/commands/eero/).

Every command that takes `DEVICE_IDENTIFIER` accepts a device ID, a MAC address, or a name. The
command lists the network's devices and uses the first one whose ID matches exactly, or whose MAC
address, display name, nickname, or hostname matches without regard to case. If nothing matches,
it prints `Device '...' not found` and the hint `Try: eero device list`, and exits with code 5.
`eero device show` also accepts a value that contains `/` (an API path or URL); it passes that
value to the API as is, and an identifier the API rejects exits with code 2.

:::danger[Restarts the mesh]
`eero device wan-access` restarts every eero on the network when the change applies. Before it asks
for confirmation, it prints the mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

`eero device block`, `unblock`, `pause`, and `unpause` ask a yes/no question before they write.
`eero device rename` and `eero device type set` are low-risk writes and don't prompt.

## Commands

| Command | Description |
|---|---|
| [`eero device block`](#eero-device-block) | Block a device from the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device labels show`](#eero-device-labels-show) | Show the labels the API stores for a device. |
| [`eero device list`](#eero-device-list) | List every device known to the network, connected or not. |
| [`eero device pause`](#eero-device-pause) | Pause a device's internet access. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device rename`](#eero-device-rename) | Set a device's nickname. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero device show`](#eero-device-show) | Show the details of one device. |
| [`eero device type set`](#eero-device-type-set) | Set a device's type. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero device unblock`](#eero-device-unblock) | Unblock a blocked device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device unpause`](#eero-device-unpause) | Resume a paused device's internet access. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device wan-access`](#eero-device-wan-access) | Allow or deny a device's access to the secondary WAN. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero device block`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Blocks a device from the network. The command finds the device, asks a yes/no question that names
it, and then compares the device's current blocked state with the request. If the device is already
blocked, it prints `Already configured as requested; no change made.`, makes no write, and exits
with code 0. Otherwise it sends the block, prints `Write accepted.` with a hint to check the result
with `eero device list`, and exits with code 1 if the API doesn't accept the write. Because this
write isn't verified against a live network, the command also prints a note that suggests
checking the result.

`--force` skips the prompt and also writes when the device is already blocked.

```console title="Synopsis"
eero device block [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the device is already blocked; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device block 00:00:5e:00:53:01
eero device block "Living Room TV" --force
```

The prompt names the device and defaults to no:

```console
Proceed with device block on Living Room TV?
Continue [y/n] (n):
```

### `eero device labels show`

Shows the labels the API stores for a device. The command finds the device first, then reads its
labels and prints the response as returned by the API. In `table`, `list`, and `text` output,
values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the
full payload. There is no command to change labels.

```console title="Synopsis"
eero device labels show [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero device labels show YOUR-DEVICE-ID
eero device labels show "Living Room TV" --output json
```

### `eero device list`

Lists every device the network knows about, with its ID, name, IP address, MAC address, status,
device type, and connection type. The name is the device's nickname, hostname, or display name,
in that order, or `Unknown`. The status is `connected`, `blocked` (connected but blocked), or
`disconnected`.

With `--output list`, each device is one line of fixed-width columns in the same order as the
table, which suits `grep`, `awk`, and `cut`. With `json` or `yaml`, the data is a list of
normalized device records. If the network has no devices, table output prints
`No devices found`, `json` and `yaml` print the envelope with an empty `data` list, and `list` and
`text` print nothing. All exit with code 0.

```console title="Synopsis"
eero device list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero device list
eero device list --output list | grep disconnected
eero device list --output json | jq -r '.data[] | select(.paused) | .display_name'
```

### `eero device pause`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Pauses a device's internet access. The device stays connected to Wi-Fi but can't reach the
internet until you unpause it. The command finds the device, asks a yes/no question that names
it, and skips the write when the device is already paused (`Already configured as requested; no
change made.`, exit code 0). Otherwise it sends the pause and prints `Write accepted.` with a hint
to check the result with `eero device list`. To pause every device in a profile, use
[`eero profile pause`](/commands/profile/#eero-profile-pause).

```console title="Synopsis"
eero device pause [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the device is already paused; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device pause "Living Room TV"
eero --non-interactive device pause YOUR-DEVICE-ID --force
```

### `eero device rename`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets a device's nickname, the name the eero app and `eero device list` show. This is a low-risk
write, so the command doesn't ask for confirmation. It doesn't compare the new name with the
current one; every run sends a write. On success it prints `Device renamed to '...'`; if the API
doesn't accept the write, it prints `Failed to rename device` and exits with code 1.

```console title="Synopsis"
eero device rename [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or current name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | — | The new nickname. Required. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device rename 00:00:5e:00:53:01 --name "Living Room TV"
```

### `eero device show`

Shows the details of one device: names, MAC and IP addresses, connection and signal details, the
eero it's connected to, its profile, blocked and paused state, and activity timestamps.

If `DEVICE_IDENTIFIER` contains `/`, the command passes it to the API as a device path or URL;
otherwise it lists the devices, finds the match, and then reads the full record. With
`--output list`, it prints one `key: value` line per field (`-` for an empty value). With `json`
or `yaml`, the data is the normalized device record.

```console title="Synopsis"
eero device show [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name, or an API path or URL for the device. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero device show "Living Room TV"
eero device show 00:00:5e:00:53:01 --output yaml
```

### `eero device type set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Sets a device's type, the category the eero app uses for its icon and grouping. This is a
low-risk write, so the command doesn't ask for confirmation. It compares the requested type with
the type from the device list and skips the write when they're equal
(`Already configured as requested; no change made.`, exit code 0). Otherwise it sends the change
and prints `Write accepted.` with a hint to check the result with `eero device show`. eeroctl
doesn't validate `DEVICE_TYPE`; the API decides which values it accepts.

```console title="Synopsis"
eero device type set [OPTIONS] DEVICE_IDENTIFIER DEVICE_TYPE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |
| `DEVICE_TYPE` | text | Yes | The new device type, as the API names it. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` writes even when the device already has this type (there is no prompt to skip); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device type set "Living Room TV" YOUR-DEVICE-TYPE
```

### `eero device unblock`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Unblocks a device so it can join the network again. The command finds the device, asks a yes/no
question that names it, and skips the write when the device isn't blocked
(`Already configured as requested; no change made.`, exit code 0). Otherwise it sends the unblock
and prints `Write accepted.` with a hint to check the result with `eero device list`.

```console title="Synopsis"
eero device unblock [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the device isn't blocked; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device unblock 00:00:5e:00:53:01
```

### `eero device unpause`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Resumes a paused device's internet access. The command finds the device, asks a yes/no question
that names it, and skips the write when the device isn't paused
(`Already configured as requested; no change made.`, exit code 0). Otherwise it sends the change
and prints `Write accepted.` with a hint to check the result with `eero device list`.

```console title="Synopsis"
eero device unpause [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the device isn't paused; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device unpause "Living Room TV" --force
```

### `eero device wan-access`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Allows or denies a device's access to the network's secondary WAN connection. Pass exactly one of
`--allow` or `--deny`; passing both or neither prints
`Exactly one of --deny or --allow is required` and exits with code 2 before any API call.

The command finds the device (it must have a MAC address), prints the mesh-restart warning and a
note that this write isn't verified against a live network, and asks you to type `REBOOT`. It
doesn't read the current setting first, so every confirmed run writes and restarts the mesh. On
success it prints `Secondary WAN access allowed.` or `Secondary WAN access denied.` and suggests
checking the result with `eero device show`; if the API doesn't accept the write, it exits with
code 1. To configure the secondary WAN itself, see [`eero network wan`](/commands/network/wan/).

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero device wan-access [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--deny` | flag | — | Deny the device secondary WAN access. Use exactly one of `--deny` and `--allow`. |
| `--allow` | flag | — | Allow the device secondary WAN access. Use exactly one of `--deny` and `--allow`. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the typed confirmation (the mesh-restart warning is still printed); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero device wan-access "Living Room TV" --deny
eero --non-interactive device wan-access 00:00:5e:00:53:01 --allow --force
```

## Output formats

`eero device list`, `eero device show`, and `eero device labels show` honor `--output` (`table`,
`list`, `json`, `yaml`, `text`). In `json` and `yaml`, the data is wrapped in the standard envelope
with these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero device list` | `eero.device.list/v1` |
| `eero device show` | `eero.device.show/v1` |
| `eero device labels show` | `eero.device.labels.show/v1` |

The write commands (`block`, `unblock`, `pause`, `unpause`, `rename`, `type set`, `wan-access`)
don't take a local `--output` option and ignore the global one: they print status messages to
stderr and nothing to stdout. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" (never for `wan-access`, which always writes) | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: both or neither of `--allow` and `--deny`, an identifier the API rejects, or a Click usage error | All; the flag check applies to `wan-access` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | No device matches `DEVICE_IDENTIFIER` | All except `list` |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `block`, `unblock`, `pause`, `unpause`, `wan-access` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
