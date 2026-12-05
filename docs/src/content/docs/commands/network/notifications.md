---
title: "eero network notifications"
description: "Reference for eero network notifications: show per-event notification settings, check for unread notifications, page through notification history, change settings with KEY=VALUE pairs, and mark everything as read."
sidebar:
  label: "notifications"
---

The `eero network notifications` commands read and change the network's notifications: which
events notify you, whether anything is unread, and the notification history. The two writes are
low-risk, so they don't ask for confirmation, and neither restarts the mesh. For task-oriented
walkthroughs, see [Network settings](/guides/network-settings/). For the network's event log, see
[`eero network events`](/commands/network/#eero-network-events).

## Commands

| Command | Description |
|---|---|
| [`eero network notifications history`](#eero-network-notifications-history) | Show the network's notification history, one page at a time. |
| [`eero network notifications mark-read`](#eero-network-notifications-mark-read) | Mark all notifications as read. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network notifications set`](#eero-network-notifications-set) | Turn individual notification events on or off. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network notifications show`](#eero-network-notifications-show) | Show which notification events are on. |
| [`eero network notifications unread`](#eero-network-notifications-unread) | Show whether the network has unread notifications. |

## Reference

### `eero network notifications history`

Shows the network's notification history, as returned by the API. When the response includes a
pagination cursor, the command shows it: as `meta.next_cursor` in `json` and `yaml` output, and as
a `next_cursor: ...` line after the data in the other formats. Pass that value to `--cursor` to get
the next page. In `table`, `list`, and `text` output, values under sensitive-looking keys are
replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network notifications history [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--cursor` | text | — | The pagination cursor from a previous page (`meta.next_cursor`). Omit it for the most recent page. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network notifications history

# Fetch the next page with the cursor from the previous one
cursor=$(eero network notifications history --output json | jq -r '.meta.next_cursor // empty')
eero network notifications history --cursor "$cursor"
```

### `eero network notifications mark-read`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Marks every notification on the network as read. It doesn't prompt. It prints a note that this
write hasn't been verified against a live network, sends the write, and prints
`Notifications marked as read.`; if the API doesn't accept the write, it prints
`Failed to mark notifications as read` and exits with code 1. There is no read-first check, so it
always writes.

This command accepts `--network-id` after the command name but doesn't apply it; to target a
specific network, put the global option before the command path, as in the example.

```console title="Synopsis"
eero network notifications mark-read [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | Accepted for consistency; this command never prompts, so it has no effect. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name (currently ignored; see above).

```bash
eero network notifications mark-read
eero --network-id YOUR-NETWORK-ID network notifications mark-read
```

### `eero network notifications set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Turns individual notification events on or off. Pass each change as `--set KEY=VALUE`, where `KEY`
is an event key shown by [`eero network notifications show`](#eero-network-notifications-show) and
`VALUE` is `true`, `false`, `1`, or `0` (any case). The command doesn't prompt.

The command checks your input before it calls the API: no `--set` at all, a value without `=`, an
empty key, or a value other than true/false/1/0 exits with code 2. It then reads the current
settings. A key that isn't already in the current settings exits with code 2
(`Unknown notification setting(s): ...`) instead of being added. If every value already matches,
it prints ``Already configured as requested; no change made. Check with `eero network notifications show`.`` and makes no write (pass `--force` to
write anyway). Otherwise it sends the full settings with your changes merged in, once, and prints
``Write accepted. Verify with `eero network notifications show`.``; if the API doesn't accept it,
it prints `Write was not applied.` and exits with code 1. If you repeat a key, the last value wins.

```console title="Synopsis"
eero network notifications set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--set` | `KEY=VALUE` | — | An event key and its new state (`true`, `false`, `1`, or `0`). Repeatable; at least one is required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` writes even when every value already matches; `--no-force` turns a global `--force` back off for this command. The command never prompts. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
# Find the event keys first
eero network notifications show --output json | jq '.data'

# Turn one event off and another on
eero network notifications set --set YOUR-EVENT-KEY=false --set YOUR-OTHER-EVENT-KEY=true
```

### `eero network notifications show`

Shows which notification events are on. The table lists each event key, sorted, with whether it's
enabled; with no settings, it prints `No notification settings available`. The event keys are the
`KEY` values that [`eero network notifications set`](#eero-network-notifications-set) accepts.

```console title="Synopsis"
eero network notifications show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network notifications show
eero network notifications show --output json
```

### `eero network notifications unread`

Shows whether the network has unread notifications. The table output is a small panel with a
`Has Unread` field; structured output contains the API's `has_unread` value.

```console title="Synopsis"
eero network notifications unread [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network notifications unread
eero network notifications unread --output json | jq '.data.has_unread'
```

## Output formats

`eero network notifications show`, `unread`, and `history` honor `--output` (`table`, `list`,
`json`, `yaml`, `text`). In `json` and `yaml`, the data is wrapped in the standard envelope with
these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero network notifications show` | `eero.network.notifications.show/v1` |
| `eero network notifications unread` | `eero.network.notifications.unread/v1` |
| `eero network notifications history` | `eero.network.notifications.history/v1` |

`history` adds `meta.next_cursor` to the envelope when the response carries a cursor.
`eero network notifications set` and `mark-read` don't take a local `--output` option and ignore
the global one: they print status messages to stderr and nothing to stdout. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: missing or malformed `--set`, an unknown setting key, or a Click usage error | All; the `--set` checks apply to `set` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
