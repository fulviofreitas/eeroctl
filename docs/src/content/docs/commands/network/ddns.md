---
title: "eero network ddns"
description: "Reference for eero network ddns: turn the network's dynamic DNS (DDNS) on or off, with a confirmation prompt and no write when the setting already matches."
sidebar:
  label: "ddns"
---

The `eero network ddns` commands turn dynamic DNS (DDNS) on or off for the network. There is no
separate read command in this group: the current setting appears as the `ddns` field of
[`eero network show`](/commands/network/#eero-network-show) and in
[`eero network security show`](/commands/network/security/#eero-network-security-show). For
task-oriented walkthroughs, see [Network settings](/guides/network-settings/).

Both commands ask a yes/no question before they write and don't restart the mesh. See
[Confirmations and safety](/guides/safety/).

## Commands

| Command | Description |
|---|---|
| [`eero network ddns disable`](#eero-network-ddns-disable) | Turn off dynamic DNS. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network ddns enable`](#eero-network-ddns-enable) | Turn on dynamic DNS. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network ddns disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off dynamic DNS. The command asks a yes/no question, then reads the network's current `ddns`
setting. If DDNS is already off, it prints
``Already configured as requested; no change made. Check with `eero network show`.``, makes no
write, and exits with code 0. Otherwise it sends the change and prints `Write accepted.` with a
suggestion to verify with `eero network show`. If the API doesn't accept the write, it prints
`Write was not applied.` and exits with code 1.

This command has no local `--network-id` option. To target a specific network, put the global
option before the command path.

```console title="Synopsis"
eero network ddns disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when DDNS is already off. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network ddns disable
eero --network-id YOUR-NETWORK-ID --non-interactive network ddns disable --force
```

### `eero network ddns enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on dynamic DNS. It works like [`eero network ddns disable`](#eero-network-ddns-disable): it
asks a yes/no question, skips the write when DDNS is already on, and prints `Write accepted.` on
success. Use the global `--network-id` before the command path to target a specific network.

```console title="Synopsis"
eero network ddns enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when DDNS is already on. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network ddns enable
```

An interactive run looks like this:

```console
$ eero network ddns enable
This write has not been verified against a live network by the SDK; check the result with `eero network show`.

Proceed with network ddns enable on network?
Continue [y/n] (n): y
Write accepted. Verify with `eero network show`.
```

## Output formats

Neither command honors `--output`. Both print status messages to stderr and nothing to stdout, so
they have no `schema` identifier. To read the setting in a structured format, use
`eero network show --output json` and read `.data.ddns`. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown network ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined or `--non-interactive` without `--force` | All |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
