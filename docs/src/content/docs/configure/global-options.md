---
title: Global options and output
description: Every eeroctl global option with its default and environment variable, where options can go on the command line, and a short sample of each output format (table, list, json, yaml, and text).
---

Global options belong to the top-level `eero` command and apply to whatever subcommand you run. Put them directly after `eero`:

```bash
eero --output json --network-id YOUR-NETWORK-ID device list
```

## Options

| Option | Default | Environment variable | Description |
| --- | --- | --- | --- |
| `--debug` | Off | `EEROCTL_DEBUG` | Turn on debug logging for eeroctl and eero-api, on stderr. |
| `-q`, `--quiet` | Off | `EEROCTL_QUIET` | Suppress non-essential output on stdout, such as success messages and table output, and two stderr notes. Some stderr messages still print; see the note below. |
| `--no-color` | Off | `EEROCTL_NO_COLOR` | Turn off colored output. |
| `-o`, `--output` | `default_output` from `config.json`, else `table` | `EEROCTL_OUTPUT` | Output format: `table`, `list`, `json`, `yaml`, or `text`. |
| `-n`, `--network-id` | `preferred_network_id` from `config.json` | `EEROCTL_NETWORK_ID` | Network to operate on. |
| `--non-interactive` | Off | `EEROCTL_NON_INTERACTIVE` | Never prompt. A command that needs confirmation fails with exit code 8. |
| `-y`, `--force`, `--yes` | Off | `EEROCTL_FORCE` | Skip confirmation prompts, including the typed `REBOOT` prompt. |
| `--accept-language` | `accept_language` from `config.json`, else `en-US` | `EEROCTL_ACCEPT_LANGUAGE` | `Accept-Language` header sent to the Eero API. |
| `--get-retries` | `get_retries` from `config.json`, else `0` | `EEROCTL_GET_RETRIES` | Extra retry attempts for read requests after a transport error or a 5xx response. Must be 0 or greater. |
| `--no-legacy-cookie` | Off (`send_legacy_cookie` is `true`) | `EEROCTL_NO_LEGACY_COOKIE` | Don't send the legacy `s=` session cookie alongside the token header. |
| `--version` | | | Print the eeroctl, Python, and eero-api versions, and exit. |
| `--help` | | | Print help and exit. Every command and group accepts `--help`. |

Running `eero` with no subcommand prints the help.

### Notes on specific options

- **`--debug`** raises the log level of the `eero` and `eeroctl` loggers only. Other libraries stay at the warning level, so debug output never includes the raw session token header.
- **`--quiet`** hides output that eeroctl prints for people. Pair it with `--output json`, `yaml`, or `list` when you want data on stdout; JSON and YAML output are still printed. On stderr, it hides only two notes: `note: confirmation prompts disabled by EEROCTL_FORCE`, and the ``note: unverified write (…)`` line that eero-api triggers while a write runs. Other stderr messages still print under `--quiet`: write results such as `Write accepted.`, `Already configured as requested; no change made.`, and `Write was not applied.`, some command-specific results such as `NAT port randomization enabled.`, the mesh-restart warning, the `This write has not been verified…` note before a confirmation prompt, and error messages.
- **`--no-color`** is the way to turn off color. The `NO_COLOR` environment variable isn't reliably honored, because eeroctl sets the color mode explicitly.
- **`--network-id`** overrides the preferred network for one command. To change the preferred network permanently, run [`eero network use`](/commands/network/#eero-network-use).
- **`--force`** and **`--non-interactive`** are covered in [Confirmations and safety](/guides/safety/).

## Where options can go

Global options must come directly after `eero`, before the command group:

```bash
eero --quiet --output json network list      # works
eero network list --quiet                     # fails: no such option
```

Some options are also declared on individual commands, so you can put them after the command name too:

| Option | Declared on |
| --- | --- |
| `-o`, `--output` | Commands that print data, such as `eero network list` and `eero device show`. |
| `-n`, `--network-id` | Most commands that act on one network. |
| `-y`, `--force` (and `--no-force`) | Most commands that change state. |
| `-f`, `--force` | Some commands that change state, such as `eero network dns mode set`, `eero network sqm enable`, `eero network guest set`, and `eero auth clear`. |

Each command's `--help` and its [command reference](/commands/overview/) page list the options it accepts. If a command doesn't declare an option, put the option after `eero` instead. For example, `eero network speedtest show` has no `--output` of its own:

```bash
eero --output json network speedtest show
```

These rules follow from that:

- Command groups such as `eero network` declare no options, so `eero network --output json list` fails. Write `eero --output json network list` or `eero network list --output json`.
- `--debug`, `--quiet`, `--no-color`, `--non-interactive`, `--accept-language`, `--get-retries`, `--no-legacy-cookie`, and `--version` exist only as global options. Always put them directly after `eero`.
- A value passed to the command wins over the global value. For example, `eero --output json network list --output yaml` prints YAML, and a command's `--no-force` turns off a global `--force` or `EEROCTL_FORCE`.

:::caution[`-o` isn't always `--output`]
On [`eero network support bundle export`](/commands/network/support/#eero-network-support-bundle-export), `-o` is short for `--out`, the file to write. Use `--output` in full, after `eero`, if you need a format there.
:::

## Output formats

Every command that prints data accepts the same five formats. The samples below come from `eero network list`; each command chooses its own columns and fields. For the full contract, including the envelope fields and how errors print, see the [output formats reference](/reference/output-formats/).

### table

The default. Rich tables for reading in a terminal. Column layout can change between releases; don't parse it.

```console
$ eero network list
                           Eero Networks
┏━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┓
┃ ID              ┃ Name     ┃ Status ┃ Public IP ┃ ISP         ┃
┡━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━┩
│ YOUR-NETWORK-ID │ Home     │ online │ 192.0.2.1 │ Example ISP │
└─────────────────┴──────────┴────────┴───────────┴─────────────┘
```

### list

Compact, one line per item, without decoration. Good for `grep`, `cut`, and `awk`.

```console
$ eero --output list network list
YOUR-NETWORK-ID  Home                       online           192.0.2.1        Example ISP
```

### json

The data wrapped in an envelope with a schema ID and metadata. Use it for scripts and `jq`.

```console
$ eero --output json network list
{
  "schema": "eero.network.list/v1",
  "data": [
    {
      "id": "YOUR-NETWORK-ID",
      "name": "Home",
      "status": "online",
      "public_ip": "192.0.2.1",
      "isp_name": "Example ISP"
    }
  ],
  "meta": {
    "timestamp": "2026-01-01T12:00:00.123456Z",
    "network_id": "YOUR-NETWORK-ID",
    "warnings": []
  }
}
```

### yaml

The same envelope as JSON, in YAML.

```console
$ eero --output yaml network list
schema: eero.network.list/v1
data:
- id: YOUR-NETWORK-ID
  name: Home
  status: online
  public_ip: 192.0.2.1
  isp_name: Example ISP
meta:
  timestamp: '2026-01-01T12:00:00.123456Z'
  network_id: YOUR-NETWORK-ID
  warnings: []
```

### text

Plain `Key: value` lines with no envelope. Keys are title-cased, booleans print as `yes` or `no`, and items in a list are separated by `---`.

```console
$ eero --output text network list
Id: YOUR-NETWORK-ID
Name: Home
Status: online
Public Ip: 192.0.2.1
Isp Name: Example ISP
```

To make a format the default, set `default_output` in [`config.json`](/configure/credentials/#configjson) or export `EEROCTL_OUTPUT`.

## Print the version

```console
$ eero --version
eero VERSION
Python PYTHON-VERSION
eero-api EERO-API-VERSION
```

## Related pages

- [Environment variables](/configure/environment-variables/)
- [Output formats reference](/reference/output-formats/)
- [Scripting and automation](/guides/scripting/)
