---
title: "eero network backup"
description: "Reference for eero network backup: show, enable, and disable Eero Plus backup internet, read cellular backup usage and events, and list, discover, check, add, update, delete, and reorder backup access points."
sidebar:
  label: "backup"
---

The `eero network backup` commands manage backup internet, the Eero Plus feature that keeps the
network online through a backup connection when the primary ISP link fails. You can turn backup
internet on or off, read its cellular usage and events, and manage the backup access points
(Wi-Fi networks the eeros can fall back to). Every command in this group needs Eero Plus; on a
network without it, they exit with code 11. To check your subscription, run
[`eero network premium`](/commands/network/#eero-network-premium). For task-oriented walkthroughs,
see [Network settings](/guides/network-settings/).

None of these commands restart the mesh. The writes ask a yes/no question before they run; pass
`--force` to skip it. See [Confirmations and safety](/guides/safety/).

## Commands

| Command | Description |
|---|---|
| [`eero network backup access-points add`](#eero-network-backup-access-points-add) | Add a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points check`](#eero-network-backup-access-points-check) | Start a backup connectivity check. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points delete`](#eero-network-backup-access-points-delete) | Delete a backup access point. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points discover`](#eero-network-backup-access-points-discover) | Show nearby backup SSIDs, or start a discovery scan with `--start`. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points list`](#eero-network-backup-access-points-list) | List the configured backup access points.  |
| [`eero network backup access-points rearrange`](#eero-network-backup-access-points-rearrange) | Set the order of the backup access points. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points update`](#eero-network-backup-access-points-update) | Change a backup access point's SSID, password, UUID, or enabled state. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup disable`](#eero-network-backup-disable) | Turn off backup internet. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup enable`](#eero-network-backup-enable) | Turn on backup internet. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup show`](#eero-network-backup-show) | Show whether backup internet is on.  |
| [`eero network backup status`](#eero-network-backup-status) | Show cellular backup usage and events.  |

## Reference

### `eero network backup access-points add`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Adds a Wi-Fi network as a backup access point. The command asks a yes/no question that names the
SSID. If you omit `--password`, it then prompts for the password twice with hidden input, so the
secret never appears in your shell history. With `--non-interactive` you must pass `--password`;
otherwise the command exits with code 2 before any prompt. On success it prints
`Backup access point added.` and suggests checking the result with
`eero network backup access-points list`. The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

```console title="Synopsis"
eero network backup access-points add [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--ssid` | text | — | The SSID of the backup access point. Required. |
| `--password` | text | prompt | The backup access point's password. When omitted, you're prompted for it with hidden input. |
| `--uuid` | text | — | An optional UUID for the backup access point. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
# Prompt for the password (recommended)
eero network backup access-points add --ssid "Neighbor Wi-Fi"

# Scripted: the password comes from an environment variable
eero --non-interactive network backup access-points add \
  --ssid "Neighbor Wi-Fi" --password "$BACKUP_WIFI_PASSWORD" --force
```

### `eero network backup access-points check`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Starts a backup connectivity check on the network. The command asks a yes/no question, then sends
the request; it doesn't wait for the check to finish. On success it prints
`Backup connectivity check started.` and suggests reading the result with
`eero network backup status`.

```console title="Synopsis"
eero network backup access-points check [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network backup access-points check
eero network backup status
```

### `eero network backup access-points delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes one backup access point. The command asks a yes/no question that names the ID, then sends
the delete. On success it prints `Backup access point deleted.`

```console title="Synopsis"
eero network backup access-points delete [OPTIONS] BACKUP_NETWORK_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `BACKUP_NETWORK_ID` | text | Yes | The backup access point's ID, as shown by `eero network backup access-points list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network backup access-points delete YOUR-BACKUP-AP-ID
```

### `eero network backup access-points discover`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Without `--start`, shows the result of the most recent backup SSID discovery: the nearby Wi-Fi
networks you could add as backup access points. This read doesn't prompt and honors `--output`.

With `--start`, starts a new discovery scan instead. That is a write: the command asks a yes/no
question, sends the request, prints `Backup SSID discovery started.`, and suggests running
`eero network backup access-points discover` again later to read the result. The `write` and
`confirm` tags apply only to `--start`.

In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with
`<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network backup access-points discover [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | flag | — | Start a new discovery scan instead of reading the last result. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | With `--start`, `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
# Start a scan, then read the result
eero network backup access-points discover --start
eero network backup access-points discover --output json
```

### `eero network backup access-points list`

Lists the configured backup access points, as the API returns them. Use the IDs it shows with
`update`, `delete`, and `rearrange`. In `table`, `list`, and `text` output, values under
sensitive-looking keys (such as passwords) are replaced with `<redacted>`. In `json` and `yaml`
output, passwords, tokens, and secrets are masked (`********` when set, `null` when unset) and the rest of the payload is
unredacted.

```console title="Synopsis"
eero network backup access-points list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network backup access-points list
eero network backup access-points list --output json
```

### `eero network backup access-points rearrange`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the order of the backup access points to the order of the IDs you pass. The command asks a
yes/no question, then sends the new order in one request. On success it prints
`Backup access points reordered.` and suggests checking the result with
`eero network backup access-points list`.

```console title="Synopsis"
eero network backup access-points rearrange [OPTIONS] ORDER...
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `ORDER` | text | Yes (one or more) | Backup access point IDs, separated by spaces, in the order you want. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network backup access-points rearrange YOUR-BACKUP-AP-ID-2 YOUR-BACKUP-AP-ID-1
```

### `eero network backup access-points update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes one backup access point. Pass at least one of `--ssid`, `--password`, `--enabled` or
`--no-enabled`, or `--uuid`; with none, the command exits with code 2. Fields you don't pass stay
unchanged.

`--password` takes an optional value. With a value, that value becomes the new password. Without a
value (`--password` alone, or the literal `--password PROMPT`), the command prompts for the
password twice with hidden input after you confirm. With `--non-interactive`, `--password` needs a
value; otherwise the command exits with code 2 before any prompt. The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

The command asks a yes/no question that names the ID, then sends the change. On success it prints
`Backup access point updated.` and suggests checking the result with
`eero network backup access-points list`.

```console title="Synopsis"
eero network backup access-points update [OPTIONS] BACKUP_NETWORK_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `BACKUP_NETWORK_ID` | text | Yes | The backup access point's ID, as shown by `eero network backup access-points list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--ssid` | text | unchanged | The new SSID. |
| `--password` | text, value optional | unchanged | The new password. Pass the option without a value to be prompted with hidden input. The value `PROMPT` is reserved and also prompts. |
| `--enabled` / `--no-enabled` | flag | unchanged | Turn the entry on or off. |
| `--uuid` | text | unchanged | The new UUID. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network backup access-points update YOUR-BACKUP-AP-ID --no-enabled
eero network backup access-points update YOUR-BACKUP-AP-ID --ssid "Neighbor Wi-Fi 5G" --password
```

### `eero network backup disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off backup internet. The command asks a yes/no question, then reads the current setting. If
backup internet is already off, it prints
``Already configured as requested; no change made. Check with `eero network backup show`.``, makes
no write, and exits with code 0. Otherwise it sends the change and prints `Write accepted.` with a
suggestion to verify with `eero network backup show`. If the API doesn't accept the write, it
prints `Write was not applied.` and exits with code 1. Without Eero Plus it prints
`Backup internet requires Eero Plus` and exits with code 11.

This command has no local `--network-id` option. To target a specific network, put the global
option before the command path.

```console title="Synopsis"
eero network backup disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when backup internet is already off. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network backup disable
eero --network-id YOUR-NETWORK-ID network backup disable --force
```

### `eero network backup enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on backup internet. It behaves like
[`eero network backup disable`](#eero-network-backup-disable): it asks a yes/no question, skips
the write when backup internet is already on, prints `Write accepted.` on success, and exits with
code 11 without Eero Plus. Use the global `--network-id` before the command path to target a
specific network.

```console title="Synopsis"
eero network backup enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when backup internet is already on. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network backup enable
```

An interactive run looks like this:

```console
$ eero network backup enable
This write has not been verified against a live network by the SDK; check the result with `eero network backup show`.

Proceed with network backup enable on network?
Continue [y/n] (n): y
Write accepted. Verify with `eero network backup show`.
```

### `eero network backup show`

Shows whether backup internet is on. The default output is a `Backup Internet` panel with an
`Enabled` line. `--output json` prints the API's backup-internet data in the standard envelope, and
`--output list` prints it as `key: value` lines; `yaml` and `text` print the same panel as `table`.
Without Eero Plus it prints `Backup internet requires Eero Plus` and exits with code 11.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network backup show [OPTIONS]
```

```bash
eero network backup show
eero --output json network backup show
```

### `eero network backup status`

Shows cellular backup usage and events, read from two API calls and combined as `usage` and
`events`. The default output is a `Backup Status` panel containing both as indented JSON.
`--output json` prints them in the standard envelope, and `--output list` prints them as
`key: value` lines; `yaml` and `text` print the same panel as `table`. Without Eero Plus it prints
`Backup internet requires Eero Plus` and exits with code 11.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network backup status [OPTIONS]
```

```bash
eero network backup status
eero --output json --network-id YOUR-NETWORK-ID network backup status | jq '.data.usage'
```

## Output formats

`eero network backup access-points list` and `eero network backup access-points discover` (without
`--start`) honor `--output` (`table`, `list`, `json`, `yaml`, `text`). `eero network backup show`
and `eero network backup status` honor only `json` and `list`, through the global option before the
command path; `yaml` and `text` print the table panel.

| Command | `schema` |
|---|---|
| `eero network backup access-points list` | `eero.network.backup.access_points.list/v1` |
| `eero network backup access-points discover` | `eero.network.backup.access_points.discover/v1` |
| `eero network backup show` | `eero.network.backup.show/v1` |
| `eero network backup status` | `eero.network.backup.status/v1` |

The write commands (`enable`, `disable`, and `access-points add|update|delete|rearrange|check|discover --start`)
print status messages to stderr and ignore `--output`. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: no field passed to `update`, a missing `--password` (or a value-less `--password`) with `--non-interactive`, an ID the API rejects, a `********` password, or a Click usage error | All; the password checks apply to `access-points add` and `access-points update` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown backup access point ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined or `--non-interactive` without `--force` | `enable`, `disable`, `access-points add`, `access-points update`, `access-points delete`, `access-points rearrange`, `access-points check`, `access-points discover --start` |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
