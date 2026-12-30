---
title: "eero network guest"
description: "Reference for eero network guest: show the guest Wi-Fi network, turn it on or off, rename it, and set or clear its password. Every write disconnects guest clients and asks for a yes/no confirmation."
sidebar:
  label: "guest"
---

The `eero network guest` commands manage the network's guest Wi-Fi: whether it's on, its name
(SSID), and its password. Every write disconnects the clients on the guest network while the change
propagates, so each one asks a yes/no question first. To change the main network's password, use
[`eero network password`](/commands/network/password/). For task-oriented walkthroughs, see
[Networks](/guides/networks/) and [Network settings](/guides/network-settings/); for how
confirmations work, see [Confirmations and safety](/guides/safety/).

None of these commands has a local `--network-id` or `--output` option. To target a network other
than your preferred one, or to choose an output format, put the
[global options](/configure/global-options/) before the command path, for example
`eero --network-id YOUR-NETWORK-ID network guest show`.

## Commands

| Command | Description |
|---|---|
| [`eero network guest disable`](#eero-network-guest-disable) | Turn off the guest network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest enable`](#eero-network-guest-enable) | Turn on the guest network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest password clear`](#eero-network-guest-password-clear) | Remove the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest password set`](#eero-network-guest-password-set) | Set the guest network's password. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest set`](#eero-network-guest-set) | Turn on the guest network and set its name, password, or both. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest show`](#eero-network-guest-show) | Show whether the guest network is on, its name, and whether it has a password. |

## Reference

### `eero network guest disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off the guest network. Guest clients disconnect. The command asks
`Proceed with network guest disable (disconnects connected clients) on network?` first, then reads
the current state. If the guest network is already off, it prints
``Already configured as requested; no change made. Check with `eero network guest show`.``, makes
no write, and exits with code 0. Otherwise it writes once and prints
``Write accepted. Verify with `eero network guest show`.``; if the API doesn't accept the write, it
prints `Write was not applied.` and exits with code 1.

```console title="Synopsis"
eero network guest disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the guest network is already off. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network guest disable
eero --network-id YOUR-NETWORK-ID network guest disable --force
```

### `eero network guest enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on the guest network with its current name and password. It behaves like
[`disable`](#eero-network-guest-disable): a yes/no confirmation, then a read of the current state,
no write when the guest network is already on, and `Write accepted.` or `Write was not applied.`
(exit code 1) otherwise.

```console title="Synopsis"
eero network guest enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the guest network is already on. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network guest enable
```

An interactive run:

```console
$ eero network guest enable

Proceed with network guest enable (disconnects connected clients) on network?
Continue [y/n] (n): y
Write accepted. Verify with `eero network guest show`.
```

### `eero network guest password clear`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Removes the guest network's password, leaving the guest network open. Guest clients disconnect
while the change propagates. After a yes/no confirmation, the command always sends the write (it
doesn't check whether a password is set). On success it prints `Guest network password cleared.`
and suggests checking with `eero network guest show`; if the API doesn't accept the write, it prints
`Failed to clear guest network password` and exits with code 1.

With the global `--output json`, `yaml`, or `text`, it prints a small result object instead of the
success message.

```console title="Synopsis"
eero network guest password clear [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
eero network guest password clear
eero --output json network guest password clear --force
```

### `eero network guest password set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the guest network's password. Guest clients disconnect while the change propagates.

If you omit `--password`, the command asks for it only after you confirm, with hidden input that
you enter twice; the password is never echoed. With `--non-interactive` and no `--password`, it
prints `--password is required when --non-interactive is set` and exits with code 2 before any
prompt or API call.

The command always sends the write once you confirm. On success it prints
`Guest network password set.` and suggests checking with `eero network guest show`; if the API
doesn't accept the write, it prints `Failed to set guest network password` and exits with code 1.
With the global `--output json`, `yaml`, or `text`, it prints a small result object instead of the
success message. [`eero network guest set --password`](#eero-network-guest-set) sends the same
password write.

The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

```console title="Synopsis"
eero network guest password set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--password` | text | — | The new guest network password. If omitted, you're prompted for it (hidden input, entered twice). Required with `--non-interactive`. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
# Prompt for the password (hidden) after the confirmation
eero network guest password set

# Scripted
eero --non-interactive network guest password set --password "$GUEST_WIFI_PASSWORD" --force
```

### `eero network guest set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on the guest network and, optionally, sets its name and password. The command always enables
the guest network, so you can't use it to rename a guest network while leaving it off. Guest
clients disconnect while the change propagates. It asks
`Proceed with network guest set (disconnects connected clients) on network?` first.

- With `--name`, `--password`, or both, it always writes: first the enable-and-name change, then
  (when you pass `--password`) the password. On success it prints `Guest network enabled`. If either
  write isn't accepted, it prints `Failed to enable guest network` and exits with code 1.
- With neither option, it behaves exactly like
  [`eero network guest enable`](#eero-network-guest-enable), including the skip when the guest
  network is already on.

Unlike `guest password set`, this command never prompts for the password; pass it with
`--password`. The command rejects the value `********`, the placeholder that read commands print, and exits with code 2 without sending the write.

```console title="Synopsis"
eero network guest set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--name` | text | — | The guest network's name (SSID). Unchanged when omitted. |
| `--password` | text | — | The guest network's password. Unchanged when omitted. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. Without `--name` or `--password`, also writes when the guest network is already on. |

```bash
eero network guest set --name "Guest"
eero network guest set --name "Guest" --password "$GUEST_WIFI_PASSWORD"
```

### `eero network guest show`

Shows whether the guest network is on, its name, and whether it has a password. The password itself
is never shown in any output format: it appears as `********` when one is set, and as `N/A` (table)
or `null` (structured output) when none is set.

```console title="Synopsis"
eero network guest show [OPTIONS]
```

```bash
eero network guest show
eero --output json network guest show
```

## Output formats

`eero network guest show` honors the global `--output` (`table`, `list`, `json`, `yaml`, `text`);
put it before the command path, because none of these commands takes a local `--output`.
`eero network guest password set` and `eero network guest password clear` print a result object
(`{"ok": true, "command": "..."}`) for `json`, `yaml`, and `text`. In `json` and `yaml`, the data
is wrapped in the standard envelope with these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero network guest show` | `eero.network.guest.show/v1` |
| `eero network guest password set` | `eero.network.guest.password.set/v1` |
| `eero network guest password clear` | `eero.network.guest.password.clear/v1` |

`eero network guest enable`, `disable`, and `set` ignore `--output`: they print status messages to
stderr and nothing to stdout. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `--non-interactive` without `--password`, a `********` password, or a Click usage error | `password set` (the `--password` check); all (usage errors) |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | `enable`, `disable`, `set`, `password set`, `password clear` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
