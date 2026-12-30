---
title: "eero network password"
description: "Reference for eero network password: set or clear the main Wi-Fi network password, with a typed DISCONNECT confirmation because every connected client drops while the change applies."
sidebar:
  label: "password"
---

The `eero network password` commands change the password of the main Wi-Fi network. Both commands
disconnect every client while the change propagates, so they ask you to type the phrase
`DISCONNECT` before they write. For the guest network's password, use
[`eero network guest password`](/commands/network/guest/). For task-oriented walkthroughs, see
[Networks](/guides/networks/) and [Network settings](/guides/network-settings/); for how
confirmations work, see [Confirmations and safety](/guides/safety/).

:::caution[Disconnects every client]
Both commands drop every connected client while the new setting propagates. Devices must reconnect
with the new password (or, after `clear`, without one). Interactively you type `DISCONNECT`; with
`--non-interactive` you must also pass `--force`.
:::

## Commands

| Command | Description |
|---|---|
| [`eero network password clear`](#eero-network-password-clear) | Remove the main Wi-Fi network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network password set`](#eero-network-password-set) | Set a new password for the main Wi-Fi network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network password clear`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Removes the password from the main Wi-Fi network. Every client disconnects while the change
propagates. The command prints a note that this write hasn't been verified against a live network
and suggests checking the result with `eero network show`, then asks you to type `DISCONNECT`.
It doesn't read the current state first, so it always sends the write once you confirm. On success
it prints `Network password cleared.`; if the API doesn't accept the write, it prints
`Failed to clear network password` and exits with code 1.

```console title="Synopsis"
eero network password clear [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network password clear
eero network password clear --network-id YOUR-NETWORK-ID --force
```

### `eero network password set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets a new password for the main Wi-Fi network. Every client disconnects while the change
propagates and must reconnect with the new password.

If you omit `--password`, the command asks for the password only after you pass the `DISCONNECT`
confirmation, with hidden input that you enter twice. The password is never echoed. With
`--non-interactive` and no `--password`, the command prints
`--password is required when --non-interactive is set` and exits with code 2 before any prompt or
API call.

The command always sends the write once you confirm (it doesn't compare against the current
password). On success it prints `Network password set.`; if the API doesn't accept the write, it
prints `Failed to set network password` and exits with code 1. Check the result with
`eero network show`.

The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

```console title="Synopsis"
eero network password set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--password` | text | — | The new network password. If omitted, you're prompted for it (hidden input, entered twice). Required with `--non-interactive`. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
# Prompt for the password (hidden) after the DISCONNECT confirmation
eero network password set

# Scripted: pass the password and skip the prompt
eero --non-interactive network password set --password "$NEW_WIFI_PASSWORD" --force
```

An interactive run without `--password`:

```console
$ eero network password set
This write has not been verified against a live network by the SDK; check the result with `eero network show`.

⚠ Warning: You are about to network password set (disconnects connected clients) network.
This is a high-impact operation that may cause service disruption.

To confirm, type DISCONNECT and press Enter:
Confirmation: DISCONNECT
Network password:
Repeat for confirmation:
Network password set.
```

## Output formats

Neither command takes a local `--output` option, and both ignore the global one: they print status
messages to stderr and nothing to stdout. To read the network after the change, use
[`eero network show`](/commands/network/#eero-network-show). See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `--non-interactive` without `--password`, a `********` password, or a Click usage error | `set` (the `--password` check); all (usage errors) |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
