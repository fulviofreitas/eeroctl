---
title: Output formats
description: Reference for eeroctl's five output formats (table, list, json, yaml, and text), the JSON and YAML envelope fields, schema IDs, meta.warnings, redaction, and how errors are printed in each format.
---

Choose a format with `--output` (`-o`), the `EEROCTL_OUTPUT` environment variable, or `default_output` in `config.json`, in that order of precedence. The default is `table`. For where `--output` can go on the command line, see [Global options and output](/configure/global-options/#where-options-can-go).

## Formats

| Format | For | Stable for parsing | Envelope |
| --- | --- | --- | --- |
| `table` | Reading in a terminal. Rich tables and panels with color. | No | No |
| `list` | `grep`, `awk`, and `cut`. One line per item, no decoration. | Line content can vary by command | No |
| `json` | Scripts, `jq`, and AI agents. | Yes | Yes |
| `yaml` | Config-style reading and YAML tooling. | Yes | Yes |
| `text` | Plain `Key: value` lines, readable without color. | Not guaranteed | No |

Use `json` or `yaml` for anything that parses the output.

## The envelope

JSON and YAML output wrap the command's result in the same envelope:

```json
{
  "schema": "eero.device.list/v1",
  "data": [],
  "meta": {
    "timestamp": "2026-01-01T12:00:00.123456Z",
    "network_id": "YOUR-NETWORK-ID",
    "warnings": []
  }
}
```

| Field | Type | Description |
| --- | --- | --- |
| `schema` | String | Identifies the shape of `data`. See [Schema IDs](#schema-ids). |
| `data` | Object, list, or `null` | The result. An object for one item, a list for several. |
| `meta.timestamp` | String | When the output was produced, in ISO 8601 UTC with a `Z` suffix and microseconds. |
| `meta.network_id` | String or null | The network the command acted on: `--network-id`, `EEROCTL_NETWORK_ID`, or the preferred network. `null` if none is set. |
| `meta.warnings` | List of strings | Notes about the command's writes. Empty when there's nothing to report. See [Warnings](#warnings). |
| `meta.next_cursor` | String | Only on paginated commands, such as `eero network events` and `eero network notifications history`. Pass it to `--cursor` to fetch the next page. |

Fields inside `data` use `snake_case` keys. Values the API didn't send are `null`. Timestamps inside `data` are strings.

## Schema IDs

Schema IDs follow the pattern:

```console
eero.<noun>.<verb>/v<N>
```

The noun and verb follow the command path. For example:

| Command | Schema |
| --- | --- |
| `eero network list` | `eero.network.list/v1` |
| `eero device list` | `eero.device.list/v1` |
| `eero eero list` | `eero.eero.list/v1` |
| `eero network dns show` | `eero.network.dns.show/v2` |
| `eero auth status` | `eero.auth.status/v2` |
| `eero profile schedule show` | `eero.profile.schedule.show/v1` |
| `eero troubleshoot doctor` | `eero.troubleshoot.doctor/v1` |
| `eero network speedtest run` | `eero.network.speedtest.run/v1` |

The version `N` increases when the shape of `data` changes in a way that could break a parser. Check `schema` in scripts that depend on specific fields. Some write commands report their result with a schema of the form `eero.mutation.<action>/v1`.

## Warnings

`meta.warnings` collects notes about writes that eero-api flagged as unverified while the command ran. Each entry has the form:

```console
note: unverified write (OPERATION); verify with `READ-COMMAND`
```

The same note is printed once on stderr, unless you pass `--quiet`. `meta.warnings` is filled whatever `--quiet` and `--debug` are set to. When it isn't empty, run the read command it names to confirm the change. See [Confirmations and safety](/guides/safety/#warnings-that-always-print).

## Format details

### table

Rich tables, panels, and colored status values. Column sets and wording can change between releases. Spinners such as `Getting devices...` appear only in table output.

### list

Compact lines without borders or color. Commands that have a dedicated list layout print fixed-width columns; others print one value per line, using each item's `name`, `display_name`, or `id`.

### text

The data rendered as `Key: value` lines:

- Keys are converted from `snake_case` to title case: `public_ip` becomes `Public Ip`.
- Booleans print as `yes` or `no`, `null` as `-`, and empty lists as `(none)`.
- Nested objects are indented by two spaces under their key.
- Items in a top-level list are separated by `---`.

### json and yaml

The envelope, pretty-printed. JSON uses two-space indentation. YAML keeps the key order of the envelope. A read with no results still prints the envelope, usually with empty or `null` `data`. Some commands keep the empty list further down: for example, `eero network forwards list` in `data.data`, and `eero profile apps list` in `data.blocked_apps`.

Some `show` commands, and `eero network dhcp leases`, implement only `json`. With `yaml` they print the table view, not an envelope:

- `eero eero led show`, `eero eero nightlight show`, `eero eero updates show`
- `eero network backup show`, `eero network backup status`, `eero network dhcp leases`, `eero network forwards show`, `eero network premium`, `eero network routing`, `eero network security show`, `eero network sqm show`, `eero network support show`, `eero network thread show`
- `eero network speedtest run`
- `eero profile schedule show`

Use `json` for these.

In `list` and `text` output, an empty result can print nothing, a message such as `No port forwards configured`, or the empty fields, depending on the command. Don't rely on empty output to detect an empty result; use `json` and check the list in `data`.

## Redaction

To keep secrets off your screen, table, list, and text output from eeroctl's generic renderer replace the values of sensitive keys with `<redacted>`. A key is sensitive when its name contains a word such as `password`, `token`, `secret`, `key`, `cookie`, `session`, `auth`, `credential`, `email`, or `phone`. MAC addresses, serial numbers, and URLs are shown.

These commands mask passwords, tokens, and secrets in every format: `network show`, `network security show`, `network dhcp show`, `network premium`, `network backup access-points list`, and `network subnets show`. In JSON and YAML output, a set value appears as `********` and an unset one as `null`.

Commands that set a password reject the value `********` and exit with code 2, so that saved output can't set the placeholder as a password.

:::caution[JSON and YAML can contain sensitive data]
Apart from that masking, JSON and YAML output aren't redacted. Output from other commands can include passwords, and any JSON or YAML output can include tokens, email addresses, phone numbers, or other identifying data. Treat saved output as sensitive, and review it before you share it.
:::

## Errors

Errors are printed on stderr as plain text, in every format. eeroctl doesn't wrap errors in an envelope, so on failure stdout is usually empty. Use the [exit code](/reference/exit-codes/) to detect failure, not the content of stdout.

| Situation | stdout | stderr | Exit code |
| --- | --- | --- | --- |
| Success | The result in the chosen format | Progress notes, warnings | 0 |
| API or authentication error | Empty | One error line, such as `Authentication required. Run 'eero auth login' first.` | 1, 3–7, 11–14 |
| Confirmation refused or required | Empty | `Error: …` | 8 |
| Usage error | Empty | Usage line, `Try '… --help' for help.`, and `Error: …` | 2 |

Exceptions to be aware of:

- Some lookups print `… not found` on stdout, with exit code 5.
- `eero troubleshoot doctor` prints its results on stdout and exits with code 1 when `overall` is `fail`.
- `eero troubleshoot ping` and `eero troubleshoot trace` print a note on stdout before the data.
- `eero network members invites` prints `{"error": "not_permitted", "message": "Not permitted for this account."}` as its `data`, with exit code 4.

## Related pages

- [Global options and output](/configure/global-options/)
- [Scripting and automation](/guides/scripting/)
- [Exit codes](/reference/exit-codes/)
