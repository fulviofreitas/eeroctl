---
title: "eero network support"
description: "Reference for eero network support: show the network's support information and export a local JSON bundle of support and diagnostics data to share with eero support."
sidebar:
  label: "support"
---

The `eero network support` commands read the support information the Eero API holds for the
network and save it, together with the network's diagnostics, to a file you can send to eero
support. For other troubleshooting commands, see [Diagnostics](/guides/diagnostics/) and
[`eero troubleshoot`](/commands/troubleshoot/).

## Commands

| Command | Description |
|---|---|
| [`eero network support bundle export`](#eero-network-support-bundle-export) | Save support and diagnostics data for the network to a local JSON file. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network support show`](#eero-network-support-show) | Show the network's support information. |

## Reference

### `eero network support bundle export`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Builds a diagnostic bundle for eero support and saves it to the file you name with `--out`. The
command prints a note that this operation isn't verified, asks a yes/no question that names the
output file (skipped with `--force`), then reads the network's support information and
diagnostics and writes them to the file as one JSON object with the keys `support` and
`diagnostics`. An existing file at that path is overwritten without another prompt. On success it
prints `Support bundle exported to FILE`.

The bundle contains the raw API responses without redaction. Review it before you share it.

This command has no local `--network-id`. To target a network other than your preferred one, put
the global option before the command path.

:::note
In this command, `-o` is the short form of `--out`, not of `--output`. The global `-o`/`--output`
still works when you place it before the command path.
:::

```console title="Synopsis"
eero network support bundle export [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--out`, `-o` | file path | — | Required. Path of the JSON file to write. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. |

```bash
eero network support bundle export --out support-bundle.json
eero --network-id YOUR-NETWORK-ID network support bundle export -o support-bundle.json --force
```

### `eero network support show`

Shows the support information the API holds for the network, as returned by the API. In the
default output, it prints the response as indented JSON inside a panel.

This command has no local options; put `--network-id` or `--output` before the command path.
It recognizes `json` (envelope with the raw response) and `list` (key/value lines); any other
format, including `yaml` and `text`, shows the panel.

```console title="Synopsis"
eero network support show [OPTIONS]
```

```bash
eero network support show
eero --output json network support show
```

## Output formats

`eero network support show` honors the global `--output json` (`schema`
`eero.network.support.show/v1`) and `--output list`; other formats show the panel. `support bundle
export` writes its JSON to the file and prints only a status line; it has no `--output` option of
its own (its `-o` means `--out`). See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | Unexpected or rate-limit error, including a file that can't be written | All |
| `2` | Invalid usage: `--out` missing, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | `bundle export` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
