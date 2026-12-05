---
title: "eero network sqm"
description: "Reference for eero network sqm: show whether Smart Queue Management (SQM, the eero's QoS feature that reduces latency under load) is on, and turn it on or off."
sidebar:
  label: "sqm"
---

The `eero network sqm` commands read and toggle Smart Queue Management (SQM), the network's
quality-of-service feature that keeps latency low when the connection is busy. The API exposes SQM
as a single on/off setting; there are no bandwidth fields to set. For context and related settings,
see [Network settings](/guides/network-settings/). To measure the effect, use
[`eero network speedtest`](/commands/network/speedtest/).

## Commands

| Command | Description |
|---|---|
| [`eero network sqm disable`](#eero-network-sqm-disable) | Turn off SQM. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network sqm enable`](#eero-network-sqm-enable) | Turn on SQM. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network sqm show`](#eero-network-sqm-show) | Show whether SQM is on. |

## Reference

### `eero network sqm disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off SQM. The command first asks a yes/no question (skipped with `--force`), then reads the
current state. If SQM is already off, it prints
``Already configured as requested; no change made. Check with `eero network sqm show`.``, makes no
write, and exits with code 0. `--force` skips only the prompt; it never forces a write of an
unchanged value. Otherwise it sends the change once and prints
``Write accepted. Verify with `eero network sqm show`.``; if the API doesn't accept the write, it
prints `Write was not applied.` and exits with code 1. All messages go to stderr.

This command has no local `--network-id`. To target a network other than your preferred one, put
the global option before the command path: `eero --network-id YOUR-NETWORK-ID network sqm disable`.

```console title="Synopsis"
eero network sqm disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
eero network sqm disable
eero --non-interactive network sqm disable --force
```

### `eero network sqm enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on SQM. It behaves like [`sqm disable`](#eero-network-sqm-disable): a yes/no prompt
(skipped with `--force`), then a read, and no write when SQM is already on. If the network doesn't
report a clear SQM state, the command treats it as different and sends the write.

```console title="Synopsis"
eero network sqm enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
eero network sqm enable
```

```console
$ eero network sqm enable

Proceed with network sqm enable on network?
Continue [y/n] (n): y
Write accepted. Verify with `eero network sqm show`.
```

### `eero network sqm show`

Shows whether SQM is on: `Yes`, `No`, or `Unknown` when the network record doesn't carry a clear
SQM value (eeroctl never guesses "off"). In JSON the value is `enabled`: `true`, `false`, or
`null`.

This command has no local options; put `--network-id` or `--output` before the command path.
It recognizes `json` and `list`; any other format, including `yaml` and `text`, shows the default
panel.

```console title="Synopsis"
eero network sqm show [OPTIONS]
```

```bash
eero network sqm show
eero --output json network sqm show
```

## Output formats

`eero network sqm show` honors the global `--output json` (envelope with `schema`
`eero.network.sqm.show/v1` and `data` `{"enabled": ...}`) and `--output list`; other formats show
the panel. `sqm enable` and `sqm disable` ignore `--output` and print their status messages to
stderr. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage (Click usage error) | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | `enable`, `disable` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
