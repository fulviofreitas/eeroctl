---
title: "eero profile"
description: "Reference for eero profile: list, create, rename, and delete profiles, pause and resume internet access, assign devices, manage bedtime schedules, and set per-profile app blocking, domain policy, and Eero Plus content filters."
sidebar:
  label: "profile"
---

The `eero profile` commands manage profiles: named groups of devices (usually one per person)
that share parental controls. You can pause a profile's internet access, give it a bedtime
schedule, block apps, allow or block domains, and turn content-category filters on or off. App
blocking, per-profile domain policy, and content filters need Eero Plus. For task-oriented
walkthroughs, see [Profiles and schedules](/guides/profiles-and-schedules/). To filter domains for
the whole network instead of one profile, use
[`eero network dns policy`](/commands/network/dns/#eero-network-dns-policy-allow). To find the
devices you assign, use [`eero device`](/commands/device/).

Every command that takes `PROFILE_IDENTIFIER` accepts a profile ID or a profile name. Names match
case-insensitively. If no profile matches, the command prints
`Profile 'NAME' not found` and exits with code 5.

None of these commands restarts the mesh. Write commands ask a yes/no question before they change
anything, except `eero profile create` (no prompt) and `eero profile delete` (you type `DELETE`).
See [Confirmations and safety](/guides/safety/).

## Commands

| Command | Description |
|---|---|
| [`eero profile apps block`](#eero-profile-apps-block) | Add one or more apps to a profile's blocked-app list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile apps list`](#eero-profile-apps-list) | List the apps blocked for a profile. Eero Plus. |
| [`eero profile apps unblock`](#eero-profile-apps-unblock) | Remove one or more apps from a profile's blocked-app list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile create`](#eero-profile-create) | Create a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero profile delete`](#eero-profile-delete) | Delete a profile after you type `DELETE`. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile devices set`](#eero-profile-devices-set) | Replace the set of devices assigned to a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns allow`](#eero-profile-dns-allow) | Allow a domain for one profile, or remove it from the profile's allow list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns block`](#eero-profile-dns-block) | Block a domain for one profile, or remove it from the profile's block list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns filters set`](#eero-profile-dns-filters-set) | Turn a profile's content-category filters on or off. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns filters show`](#eero-profile-dns-filters-show) | Show a profile's content-category filters and whether they can apply. Eero Plus. |
| [`eero profile list`](#eero-profile-list) | List every profile on the network. |
| [`eero profile pause`](#eero-profile-pause) | Pause internet access for every device in a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile rename`](#eero-profile-rename) | Rename a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule clear`](#eero-profile-schedule-clear) | Delete every schedule entry of a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule delete`](#eero-profile-schedule-delete) | Delete one schedule entry of a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule set`](#eero-profile-schedule-set) | Create or change a profile's "Bedtime" schedule entry. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule show`](#eero-profile-schedule-show) | Show a profile's schedule entries and their IDs. |
| [`eero profile schedule update`](#eero-profile-schedule-update) | Change selected fields of one schedule entry. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile show`](#eero-profile-show) | Show the details of one profile. |
| [`eero profile unpause`](#eero-profile-unpause) | Resume internet access for a paused profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero profile apps block`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Adds one or more apps to a profile's blocked-app list. Requires Eero Plus; without it, the command
prints `This feature requires Eero Plus` and exits with code 11.

The API replaces the whole blocked-app list on every write, so the command reads the current list
and adds your apps to it. After you confirm, it prints the full list it is about to send to stderr
(`Blocked applications after this change: [...]`), sends it, and prints `✓ APP blocked` for each
app you named. If the current list comes back in a shape eeroctl doesn't recognize, the command
refuses to write and exits with code 1, so it never replaces your list with a guess. It doesn't
skip the write when the apps are already blocked.

```console title="Synopsis"
eero profile apps block [OPTIONS] PROFILE_IDENTIFIER APPS...
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `APPS` | text | Yes (one or more) | App identifiers to block, separated by spaces. Use the identifiers that `eero profile apps list` shows. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile apps block "Kids" tiktok
eero profile apps block YOUR-PROFILE-ID tiktok facebook --force
```

### `eero profile apps list`

Lists the apps blocked for a profile, sorted by identifier, or prints `No blocked applications`.
Requires Eero Plus (exit code 11 otherwise). If the API returns the list in a shape eeroctl
doesn't recognize, the command exits with code 1.

```console title="Synopsis"
eero profile apps list [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile apps list "Kids"
eero profile apps list "Kids" --output json | jq -r '.data.blocked_apps[]'
```

### `eero profile apps unblock`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Removes one or more apps from a profile's blocked-app list. It works like
[`apps block`](#eero-profile-apps-block): it reads the current list, removes your apps, prints the
list it is about to send, replaces the list, and prints `✓ APP unblocked` for each app. Apps that
weren't blocked are ignored. Requires Eero Plus (exit code 11 otherwise).

```console title="Synopsis"
eero profile apps unblock [OPTIONS] PROFILE_IDENTIFIER APPS...
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `APPS` | text | Yes (one or more) | App identifiers to unblock, separated by spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile apps unblock "Kids" tiktok
```

### `eero profile create`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Creates a profile with the name you give. This write doesn't ask for confirmation. On success it
prints `Profile created: NAME (ID)`, or, with `--output json`, `yaml`, `text`, or `list`, the new
profile's details. If the API doesn't return a success code, it prints
`Failed to create profile` and exits with code 1. Assign devices to the new profile with
[`eero profile devices set`](#eero-profile-devices-set).

```console title="Synopsis"
eero profile create [OPTIONS] NAME
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `NAME` | text | Yes | Name of the new profile. Quote names that contain spaces. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile create "Kids"
eero profile create "Guest" --output json | jq -r '.data.id'
```

### `eero profile delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes a profile. This is a high-impact write: interactively, you must type `DELETE` to proceed;
any other input exits with code 8. With `--non-interactive`, you must also pass `--force`. On
success it prints `Profile deleted`.

```console title="Synopsis"
eero profile delete [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile delete "Guest"
eero --non-interactive profile delete YOUR-PROFILE-ID --force
```

```console
$ eero profile delete "Guest"

⚠ Warning: You are about to profile delete Guest.
This is a high-impact operation that may cause service disruption.

To confirm, type DELETE and press Enter:
Confirmation: DELETE
Profile deleted
```

### `eero profile devices set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Replaces the set of devices assigned to a profile with exactly the devices you list. Devices that
are in the profile now but not in your list are removed from it. Each device can be given as a
device ID, MAC address, or name (display name, nickname, or hostname; case-insensitive). If any
device doesn't match, the command prints `Device(s) not found: ...` and exits with code 5 before
asking for confirmation.

After you confirm, the command reads the profile's current devices. If they already match your
list, it prints `Already configured as requested; no change made.` and exits with code 0. With
`--force`, it skips the prompt and writes even when nothing changed.

```console title="Synopsis"
eero profile devices set [OPTIONS] PROFILE_IDENTIFIER DEVICES...
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `DEVICES` | text | Yes (one or more) | The devices the profile should contain, by device ID, MAC address, or name, separated by spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile devices set "Kids" "Living Room TV" 00:00:5e:00:53:01
eero profile devices set YOUR-PROFILE-ID YOUR-DEVICE-ID
```

### `eero profile dns allow`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Allows a domain for one profile, or removes it from the profile's allow list with `--delete`. Use
`--override` when the domain is currently blocked for the profile and you want the allow to take
its place. Requires Eero Plus (exit code 11 otherwise). It asks a yes/no question before writing
and doesn't check whether the domain is already allowed. On success it prints
`'example.com' allowed`. For the whole network, use
[`eero network dns policy allow`](/commands/network/dns/#eero-network-dns-policy-allow).

```console title="Synopsis"
eero profile dns allow [OPTIONS] PROFILE_IDENTIFIER DOMAIN
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `DOMAIN` | text | Yes | The domain to allow, for example `example.com`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--override` | flag | — | Override an existing block of this domain for the profile. |
| `--delete` | flag | — | Remove the domain from the profile's allow list instead of adding it. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile dns allow "Kids" example.com
eero profile dns allow "Kids" example.com --override
eero profile dns allow "Kids" example.com --delete
```

### `eero profile dns block`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Blocks a domain for one profile, or removes it from the profile's block list with `--delete`. Use
`--override` when the domain is currently allowed for the profile and you want the block to take
its place. Requires Eero Plus (exit code 11 otherwise). It asks a yes/no question before writing
and doesn't check whether the domain is already blocked. On success it prints
`'example.com' blocked`. For the whole network, use
[`eero network dns policy block`](/commands/network/dns/#eero-network-dns-policy-block).

```console title="Synopsis"
eero profile dns block [OPTIONS] PROFILE_IDENTIFIER DOMAIN
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `DOMAIN` | text | Yes | The domain to block, for example `example.com`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--override` | flag | — | Override an existing allow of this domain for the profile. |
| `--delete` | flag | — | Remove the domain from the profile's block list instead of adding it. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile dns block "Kids" example.com
eero profile dns block "Kids" example.net --delete --force
```

### `eero profile dns filters set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns a profile's content-category filters on or off. Name each filter with `--enable` or
`--disable`; filters you don't name keep their current state. The filter names are:

`block_gaming_content`, `block_illegal_content`, `block_messaging_content`,
`block_pornographic_content`, `block_shopping_content`, `block_social_content`,
`block_streaming_content`, `block_violent_content`, `safe_search_enabled`, and
`youtube_restricted`.

Content filters need Eero Plus, and they apply only while the network's DNS-policy subsystem is on
(`premium_dns.dns_policies_enabled`). The command:

1. Exits with code 2 if you pass no filter, or the same filter to both `--enable` and `--disable`.
1. Checks the DNS-policy subsystem, prints the requirement note to stderr, and prints a warning if
   the subsystem is off.
1. Asks for confirmation, listing each change (for example, `block_gaming_content=on`).
1. Reads the current filters. If every named filter already has the requested state, it prints
   `Already configured as requested; no change made.` and exits with code 0. Otherwise it sends
   only the filters that differ (with `--force`, it sends all of them even if nothing differs).
1. Reads the filters back. If any filter didn't change, it prints
   `The API accepted the change but did not apply it` with the filter names (and the reason, when
   the subsystem is off) and exits with code 6. The API can accept the write without applying it,
   so this read-back is the only reliable success check.

```console title="Synopsis"
eero profile dns filters set [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--enable` | one of the filter names | — | A filter to turn on. Repeatable. |
| `--disable` | one of the filter names | — | A filter to turn off. Repeatable. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile dns filters set "Kids" --enable block_gaming_content
eero profile dns filters set "Kids" --enable safe_search_enabled --enable youtube_restricted --disable block_social_content
```

### `eero profile dns filters show`

Shows the state of each of the ten content-category filters for a profile (`on`, `off`, or
`unknown`), followed by the state of the network's DNS-policy subsystem (`enabled`, `disabled`, or
`unknown`) and a note that filters apply only while that subsystem is on. If the subsystem is off,
it also prints a warning to stderr. Requires Eero Plus (exit code 11 otherwise).

Structured output contains `profile`, `dns_policies_enabled`, `is_content_filters_set`, and a
`filters` object that maps each filter name to `true`, `false`, or `null`.

```console title="Synopsis"
eero profile dns filters show [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile dns filters show "Kids"
eero profile dns filters show "Kids" --output json | jq '.data.filters'
```

### `eero profile list`

Lists every profile on the network with its ID, name, status (`Active` or `Paused`), whether a
schedule is enabled, whether it is the default profile, whether Eero Plus features are on for it,
and its device count. If the network has no profiles, table output
prints `No profiles found`, `json` and `yaml` print the envelope with an empty `data` list, and
`list` and `text` print nothing. All exit with code 0.

With `--output list`, each profile is one line of space-separated columns in the same order: ID,
name, `active` or `paused`, `enabled` or `-`, `yes` or `-` (default), `yes` or `-` (Eero Plus),
and the device count.

```console title="Synopsis"
eero profile list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile list
eero profile list --output json | jq -r '.data[] | select(.paused) | .name'
```

### `eero profile pause`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Pauses internet access for every device in a profile. After you confirm, the command checks the
profile's current state. If it is already paused, it prints
`Already configured as requested; no change made.` and exits with code 0; with `--force`, it skips
the prompt and sends the pause anyway. When the write is accepted, it prints `Write accepted.` to stderr with a
hint to verify the result with `eero profile list`.

The pause lasts until you run [`eero profile unpause`](#eero-profile-unpause). The `--duration`
option is accepted, but the current version doesn't send it to the API, so it has no effect.

```console title="Synopsis"
eero profile pause [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--duration`, `-d` | text | — | Intended pause length, such as `30m` or `1h`. Currently ignored: the pause doesn't end on its own. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile pause "Kids"
eero --non-interactive profile pause YOUR-PROFILE-ID --force
```

### `eero profile rename`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Renames a profile. The prompt shows the old and new names (`Kids → Schoolkids`). The command
doesn't check whether the profile already has the new name. On success it prints
`Profile renamed to 'NEW_NAME'`.

```console title="Synopsis"
eero profile rename [OPTIONS] PROFILE_IDENTIFIER NEW_NAME
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or current name. |
| `NEW_NAME` | text | Yes | The new name. Quote names that contain spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile rename "Kids" "Schoolkids"
```

### `eero profile schedule clear`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes every schedule entry of a profile, one by one. On success it prints
`Schedule cleared (N entry(ies))`, where N is the number of entries deleted (0 when there was
nothing to clear). If any deletion fails, it prints `Failed to clear schedule` and exits with
code 1.

```console title="Synopsis"
eero profile schedule clear [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile schedule clear "Kids"
```

### `eero profile schedule delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes one schedule entry of a profile. Find the entry's ID with
[`eero profile schedule show`](#eero-profile-schedule-show), which prints it after each entry. If
no entry matches, the command prints `Schedule 'ID' not found` and exits with code 5 before asking
for confirmation. On success it prints `Schedule deleted`.

```console title="Synopsis"
eero profile schedule delete [OPTIONS] PROFILE_IDENTIFIER SCHEDULE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `SCHEDULE_ID` | text | Yes | The schedule entry's ID, as shown by `eero profile schedule show` (the last segment of the entry's URL). |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile schedule delete "Kids" YOUR-SCHEDULE-ID
```

### `eero profile schedule set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets a profile's bedtime: a daily window, between `--start` and `--end`, during which the profile's
internet access is paused. The command manages the one schedule entry named `Bedtime`:

- If the profile has no `Bedtime` entry, it creates one.
- If it has one, it changes that entry in place (and turns it on) instead of adding a second one.
- If the existing entry already has the same start, end, and days and is on, it prints
  `Already configured as requested; no change made.` and exits with code 0 after you confirm.
  With `--force`, it skips the prompt and writes anyway.

`--days` accepts full day names or three-letter abbreviations in any case, separated by commas.
Without `--days`, the entry applies every day. An unknown day name is a usage error (exit code 2).
The command doesn't check the `HH:MM` format itself; the API rejects invalid times.

To change other entries, or a single field of an entry, use
[`eero profile schedule update`](#eero-profile-schedule-update).

```console title="Synopsis"
eero profile schedule set [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | time (`HH:MM`) | — | When the pause starts. Required. |
| `--end` | time (`HH:MM`) | — | When the pause ends. Required. |
| `--days` | comma-separated day names | every day | Days the entry applies to, for example `mon,tue,wed,thu,fri` or `Saturday,Sunday`. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile schedule set "Kids" --start 21:00 --end 07:00
eero profile schedule set "Kids" --start 22:00 --end 06:30 --days mon,tue,wed,thu,fri
```

### `eero profile schedule show`

Shows a profile's schedule entries, one per line, numbered: the name, `enabled` or `disabled`,
the days, the start and end times, and the entry's ID. Use the ID with
`eero profile schedule update` and `eero profile schedule delete`. Prints `No schedules set` when
the profile has none.

```console title="Synopsis"
eero profile schedule show [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile schedule show "Kids"
eero profile schedule show "Kids" --output json | jq '.data.schedules'
```

### `eero profile schedule update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes one schedule entry of a profile. Only the options you pass change; the others keep their
current values. Pass at least one of `--name`, `--start`, `--end`, `--days`, `--enable`, or
`--disable`; otherwise the command exits with code 2. If no entry matches `SCHEDULE_ID`, it prints
`Schedule 'ID' not found` and exits with code 5.

After you confirm, it compares the requested fields with the entry. If they already match, it
prints `Already configured as requested; no change made.` and exits with code 0; with `--force`,
it skips the prompt and writes anyway. The update reads the entry, merges your changes, and sends
the whole entry back, so a change someone else makes in between is overwritten. Check the result
with `eero profile schedule show`.

```console title="Synopsis"
eero profile schedule update [OPTIONS] PROFILE_IDENTIFIER SCHEDULE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |
| `SCHEDULE_ID` | text | Yes | The schedule entry's ID, as shown by `eero profile schedule show`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | unchanged | New name for the entry. |
| `--start` | time (`HH:MM`) | unchanged | New start time. |
| `--end` | time (`HH:MM`) | unchanged | New end time. |
| `--days` | comma-separated day names | unchanged | New days, as full names or three-letter abbreviations in any case. |
| `--enable` / `--disable` | flag | unchanged | Turn the entry on or off. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile schedule update "Kids" YOUR-SCHEDULE-ID --start 20:30
eero profile schedule update "Kids" YOUR-SCHEDULE-ID --days sat,sun --disable
```

### `eero profile show`

Shows the details of one profile. A plain ID or name is looked up in the profile list. A value
that contains `/` (a profile path or URL) is sent to the API as is; if the API rejects its shape,
the command exits with code 2. With `--output list`, it prints one `Field: value` line per detail.

```console title="Synopsis"
eero profile show [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID, name, or profile URL. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero profile show "Kids"
eero profile show YOUR-PROFILE-ID --output yaml
```

### `eero profile unpause`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Resumes internet access for a paused profile. Like [`eero profile pause`](#eero-profile-pause), it
asks for confirmation, then skips the write (exit code 0) if the profile isn't paused, unless you
pass `--force`.

```console title="Synopsis"
eero profile unpause [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | Profile ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when nothing would change; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero profile unpause "Kids"
```

## Output formats

These commands honor `--output`:

| Command | Formats | `schema` |
|---|---|---|
| `eero profile list` | all | `eero.profile.list/v1` |
| `eero profile show` | all | `eero.profile.show/v1` |
| `eero profile create` | all | `eero.profile.create/v1` |
| `eero profile dns filters show` | all | `eero.profile.dns.filters.show/v1` |
| `eero profile apps list` | `json`, `yaml`, `list`, `table` | `eero.profile.apps.list/v1` |
| `eero profile schedule show` | `json`, `list`, `table` | `eero.profile.schedule.show/v1` |

`eero profile apps list` prints the standard envelope with `--output yaml`. `eero profile schedule
show` accepts `--output yaml` but prints the default human-readable view instead. Both do the same
with `--output text`. With `--output list`, they print `key: value` text. The exception is a profile
with no blocked apps: `apps list` then prints the structured result for `text` too.

The other commands (`apps block|unblock`, `delete`, `devices set`, `dns allow|block`,
`dns filters set`, `pause`, `unpause`, `rename`, `schedule clear|delete|set|update`) don't take a
local `--output` option and ignore the global one; they print status messages. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, an unrecognized blocked-app list or schedule entry without a URL, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: missing argument, unknown `--days` or filter name, nothing to change, a filter in both `--enable` and `--disable`, or a profile reference the API rejects | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Profile, device, or schedule entry not found | All |
| `6` | `dns filters set`: the API accepted the change but didn't apply it; other commands: the API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | All write commands except `create` |
| `11` | Eero Plus required | `apps list`, `apps block`, `apps unblock`, `dns allow`, `dns block`, `dns filters show`, `dns filters set` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
