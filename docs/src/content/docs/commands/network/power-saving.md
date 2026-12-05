---
title: "eero network power-saving"
description: "Reference for eero network power-saving: turn the network's power-saving mode on or off (this restarts the mesh) and list, create, update, and delete power-saving schedules."
sidebar:
  label: "power-saving"
---

The `eero network power-saving` commands manage the network's power-saving mode and the schedules
that control when it applies. Turning power saving on or off restarts the mesh; the schedule
commands don't, and ask a yes/no question instead. For task-oriented walkthroughs, see
[Network settings](/guides/network-settings/).

:::danger[Restarts the mesh]
`eero network power-saving enable` and `eero network power-saving disable` restart every eero on the
network when the change applies. Before it asks for confirmation, each command prints the
mesh-restart warning, and it prints it even when you pass `--force`:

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
| [`eero network power-saving disable`](#eero-network-power-saving-disable) | Turn off power saving for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving enable`](#eero-network-power-saving-enable) | Turn on power saving for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules create`](#eero-network-power-saving-schedules-create) | Create a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules delete`](#eero-network-power-saving-schedules-delete) | Delete a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules list`](#eero-network-power-saving-schedules-list) | List the network's power-saving schedules. |
| [`eero network power-saving schedules update`](#eero-network-power-saving-schedules-update) | Change one or more fields of a power-saving schedule. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network power-saving disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off power saving for the network and, optionally, turns the power-saving schedule on or off
in the same write. The command prints the mesh-restart warning and a note that this write hasn't
been verified against a live network, then asks you to type `REBOOT`.

After you confirm, it reads the network's current power-saving state. If it already matches
(power saving off, and the schedule state you passed, if any), it prints
``Already configured as requested; no change made. Check with `eero network power-saving schedules list`.``,
makes no write, and doesn't restart the mesh. Otherwise it writes once and prints
`Write accepted.` with the same check command; if the API doesn't accept the write, it prints
`Write was not applied.` and exits with code 1.

```console title="Synopsis"
eero network power-saving disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--schedule-enabled` / `--no-schedule-enabled` | flag | unchanged | Turn the power-saving schedule on or off as part of the same write. When omitted, the schedule setting isn't changed. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the `REBOOT` prompt and writes even when the state already matches; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network power-saving disable
eero --non-interactive network power-saving disable --no-schedule-enabled --force
```

### `eero network power-saving enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on power saving for the network and, optionally, turns the power-saving schedule on or off in
the same write. It works like [`disable`](#eero-network-power-saving-disable): the mesh-restart
warning, the typed `REBOOT` confirmation, a read of the current state, no write when it already
matches, and `Write accepted.` or `Write was not applied.` (exit code 1) otherwise.

```console title="Synopsis"
eero network power-saving enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--schedule-enabled` / `--no-schedule-enabled` | flag | unchanged | Turn the power-saving schedule on or off as part of the same write. When omitted, the schedule setting isn't changed. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the `REBOOT` prompt and writes even when the state already matches; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network power-saving enable
eero network power-saving enable --schedule-enabled
```

### `eero network power-saving schedules create`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Creates a power-saving schedule. You give the schedule a name, the days it applies to (one `--day`
per day), and a start and end time. Each day can be a full name or a three-letter abbreviation in
any case (`Monday`, `mon`, `MON`); the command sends the capitalized full name that the API
requires and drops duplicates. An unknown day exits with code 2 before any prompt. The start and
end times are passed to the API unchanged.

After a yes/no confirmation, the command creates the schedule and prints
`Power-saving schedule created.` and suggests checking with
`eero network power-saving schedules list`. If the API doesn't accept the write, it prints
`Failed to create power-saving schedule` and exits with code 1. It doesn't restart the mesh.

```console title="Synopsis"
eero network power-saving schedules create [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | — | The schedule's name. Required. |
| `--day` | day name | — | A day the schedule applies to: a full name or three-letter abbreviation, any case. Required; repeat for each day. |
| `--start-time` | text | — | The time the schedule starts, for example `23:00`. Required. |
| `--end-time` | text | — | The time the schedule ends, for example `06:00`. Required. |
| `--enabled` / `--no-enabled` | flag | `--enabled` | Whether the new schedule is active. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network power-saving schedules create \
  --name "Overnight" --day mon --day tue --day wed --day thu --day fri \
  --start-time 23:00 --end-time 06:00
```

### `eero network power-saving schedules delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes a power-saving schedule. After a yes/no confirmation, it prints
`Power-saving schedule deleted.`; if the API doesn't accept the write, it prints
`Failed to delete power-saving schedule` and exits with code 1. It doesn't restart the mesh.

```console title="Synopsis"
eero network power-saving schedules delete [OPTIONS] SCHEDULE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `SCHEDULE_ID` | text | Yes | The schedule's ID, from `eero network power-saving schedules list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network power-saving schedules delete YOUR-SCHEDULE-ID
```

### `eero network power-saving schedules list`

Lists the network's power-saving schedules, as returned by the API. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml`
output the full payload. Use it to find a schedule's ID for `update` and `delete`.

```console title="Synopsis"
eero network power-saving schedules list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network power-saving schedules list
eero network power-saving schedules list --output json
```

### `eero network power-saving schedules update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes one or more fields of a power-saving schedule; fields you don't pass stay as they are.
With no field options at all, the command prints `At least one field must be supplied to update`
and exits with code 2 before any prompt. `--day` works as for
[`create`](#eero-network-power-saving-schedules-create); passing any `--day` replaces the
schedule's whole day list.

After a yes/no confirmation, it prints `Power-saving schedule updated.` and suggests checking with
`eero network power-saving schedules list`. If the API doesn't accept the write, it prints
`Failed to update power-saving schedule` and exits with code 1. It doesn't restart the mesh.

```console title="Synopsis"
eero network power-saving schedules update [OPTIONS] SCHEDULE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `SCHEDULE_ID` | text | Yes | The schedule's ID, from `eero network power-saving schedules list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | — | The schedule's new name. |
| `--day` | day name | — | A day the schedule applies to: a full name or three-letter abbreviation, any case. Repeatable; replaces the current days. |
| `--start-time` | text | — | The new start time, for example `23:00`. |
| `--end-time` | text | — | The new end time, for example `07:00`. |
| `--enabled` / `--no-enabled` | flag | unchanged | Turn the schedule on or off without deleting it. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network power-saving schedules update YOUR-SCHEDULE-ID --end-time 07:00
eero network power-saving schedules update YOUR-SCHEDULE-ID --no-enabled
eero network power-saving schedules update YOUR-SCHEDULE-ID --day sat --day sun
```

## Output formats

Only `eero network power-saving schedules list` honors `--output` (`table`, `list`, `json`,
`yaml`, `text`). In `json` and `yaml`, the data is wrapped in the standard envelope with this
`schema` identifier:

| Command | `schema` |
|---|---|
| `eero network power-saving schedules list` | `eero.network.power_saving.schedules.list/v1` |

The write commands (`enable`, `disable`, `schedules create|update|delete`) don't take a local
`--output` option and ignore the global one: they print status messages to stderr and nothing to
stdout. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: unknown `--day`, `schedules update` with no fields, a missing required option, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network or schedule wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `enable`, `disable`, `schedules create`, `schedules update`, `schedules delete` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
