---
title: "eero network thread"
description: "Reference for eero network thread: show the network's Thread smart-home protocol information, turn Thread credential syncing on or off, and regenerate the network's Thread credentials."
sidebar:
  label: "thread"
---

The `eero network thread` commands read the network's Thread information (the low-power mesh
protocol that smart-home devices use) and manage its credentials. Turning Thread itself on or off
is a security setting: use
[`eero network security thread enable|disable`](/commands/network/security/#eero-network-security-thread-enable).
For related settings, see [Network settings](/guides/network-settings/).

## Commands

| Command | Description |
|---|---|
| [`eero network thread set`](#eero-network-thread-set) | Turn Thread credential syncing on or off, or regenerate Thread credentials. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network thread show`](#eero-network-thread-show) | Show the network's Thread protocol information. |

## Reference

### `eero network thread set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Updates Thread settings. Pass `--credential-syncing` or `--no-credential-syncing` to turn
credential syncing on or off, `--regenerate` to generate new Thread credentials for the network,
or both. With neither, the command prints
`At least one of --credential-syncing/--no-credential-syncing or --regenerate is required` and
exits with code 2 before any prompt.

The command prints a note that the write isn't verified, asks a yes/no question (skipped with
`--force`), and then sends each requested change in turn (credential syncing first). It doesn't
read the current state, so it always writes. If every request is accepted, it prints
`Thread settings updated.`; otherwise `Failed to update Thread settings` and exits with code 1.

This command has no local `--network-id`. To target a network other than your preferred one, put
the global option before the command path.

```console title="Synopsis"
eero network thread set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--credential-syncing` / `--no-credential-syncing` | flag | unchanged | Turn Thread credential syncing on or off. |
| `--regenerate` | flag | — | Regenerate the network's Thread credentials. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
eero network thread set --credential-syncing
eero network thread set --no-credential-syncing
eero --network-id YOUR-NETWORK-ID network thread set --regenerate --force
```

### `eero network thread show`

Shows the network's Thread protocol information, as returned by the API. In the default output,
it prints the response as indented JSON inside a panel. Keys and credentials are shown as `********`
in every format, or as `null` when they aren't set.

This command has no local options; put `--network-id` or `--output` before the command path.
`json` and `yaml` print the envelope with the raw response, and `list` and `text` print key/value
lines.

```console title="Synopsis"
eero network thread show [OPTIONS]
```

```bash
eero network thread show
eero --output json network thread show
```

## Output formats

`eero network thread show` honors every value of the global `--output` option (`schema`
`eero.network.thread.show/v1`). `thread set`
ignores `--output` and prints status messages to stderr. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept a write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `thread set` with no setting to change, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | `set` |
| `12` | Thread isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
