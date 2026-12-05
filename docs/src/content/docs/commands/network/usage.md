---
title: "eero network usage"
description: "Reference for eero network usage: read data usage for the whole network, per device, per eero, per profile, and for unprofiled devices over a time window, and view or set the data usage report settings."
sidebar:
  label: "usage"
---

The `eero network usage` commands report how much data the network uses, broken down by device,
eero, or profile, and manage the data usage report settings. For walkthroughs, see
[Usage and activity](/guides/usage-and-activity/). For per-device activity categories (Eero Plus),
see [`eero activity`](/commands/activity/).

## Time windows

Every read except `report show` takes the same window options. Timestamps are ISO-8601 in UTC
with a trailing `Z`, for example `2026-09-21T00:00:00Z`; a date alone, a time without `Z`, or an
explicit offset such as `+01:00` exits with code 2 before any request. When you omit them:

- `--end` defaults to the current time.
- `--start` defaults to `--end` minus 24 hours for `--cadence hourly`, or minus 7 days for
  `--cadence daily` or no cadence.

If the resulting `--start` isn't before `--end`, the command exits with code 2. `--cadence` is
required for `summary`, `device`, `eeros`, `eero`, `profile`, and `unprofiled`, and optional for
`breakdown` and `devices`. `--timezone` takes an IANA name such as `America/New_York`; when you omit
it, eeroctl doesn't send one.

## Commands

| Command | Description |
|---|---|
| [`eero network usage breakdown`](#eero-network-usage-breakdown) | Show the network's data usage breakdown over a time window. |
| [`eero network usage device`](#eero-network-usage-device) | Show one device's data usage, by MAC address. |
| [`eero network usage devices`](#eero-network-usage-devices) | Show data usage per device, optionally for one profile. |
| [`eero network usage eero`](#eero-network-usage-eero) | Show data usage through one eero. |
| [`eero network usage eeros`](#eero-network-usage-eeros) | Show a data usage summary for each eero. |
| [`eero network usage profile`](#eero-network-usage-profile) | Show one profile's data usage. |
| [`eero network usage report set`](#eero-network-usage-report-set) | Set the data usage report cadence and notification day. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network usage report show`](#eero-network-usage-report-show) | Show the data usage report settings. |
| [`eero network usage summary`](#eero-network-usage-summary) | Show network-wide data usage over a time window. |
| [`eero network usage unprofiled`](#eero-network-usage-unprofiled) | Show data usage for devices that aren't in a profile. |

## Reference

### `eero network usage breakdown`

Shows how the network's data usage breaks down over the time window. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage breakdown [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`, or no cadence) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | not sent | Bucket size of the returned data. When omitted, the default window is 7 days. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage breakdown
eero network usage breakdown --cadence daily --start 2026-09-01T00:00:00Z --end 2026-09-08T00:00:00Z --output json
```

### `eero network usage device`

Shows data usage for one device, identified by its MAC address, over the time window. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage device [OPTIONS] DEVICE_MAC
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_MAC` | MAC address | Yes | The device's MAC address, as shown by `eero device list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage device 00:00:5e:00:53:01 --cadence daily
eero network usage device 00:00:5e:00:53:01 --cadence hourly --timezone America/New_York --output json
```

### `eero network usage devices`

Shows data usage per device over the time window. Use `--profile` to include only the devices in one profile. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage devices [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--profile` | text | — | ID of a profile; only that profile's devices are included. See `eero profile list`. |
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`, or no cadence) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | not sent | Bucket size of the returned data. When omitted, the default window is 7 days. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage devices --cadence daily
eero network usage devices --profile YOUR-PROFILE-ID --output json
```

### `eero network usage eero`

Shows data usage through one eero over the time window. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage eero [OPTIONS] EERO_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EERO_ID` | text | Yes | The eero's ID, as shown by `eero eero list`. Pass the bare ID. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage eero YOUR-EERO-ID --cadence daily
```

### `eero network usage eeros`

Shows a data usage summary for each eero on the network over the time window. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage eeros [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage eeros --cadence daily
eero network usage eeros --cadence hourly --output yaml
```

### `eero network usage profile`

Shows data usage for the devices in one profile over the time window. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage profile [OPTIONS] PROFILE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_ID` | text | Yes | The profile's ID, as shown by `eero profile list`. Pass the bare ID. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage profile YOUR-PROFILE-ID --cadence daily
```

### `eero network usage report set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Replaces the data usage report settings. The API requires both values, so this is a full
replace, not a partial update. The command doesn't ask for confirmation, but it prints a note that
the write isn't verified. It then reads the current settings: if they already match, it prints
``Already configured as requested; no change made. Check with `eero network usage report show`.``,
makes no write, and exits with code 0. With `--force` (local or global), it writes anyway.
Otherwise it sends the change once and prints
``Write accepted. Verify with `eero network usage report show`.``; if the API doesn't accept the
write, it prints `Write was not applied.` and exits with code 1. Messages go to stderr.

```console title="Synopsis"
eero network usage report set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--cadence` | `daily` \| `hourly` | — | Required. Report cadence. |
| `--notification-day` | text | — | Required. The day value for the report notification, forwarded to the API unchanged. Use the format `eero network usage report show` returns. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` writes even when the settings already match (there is no prompt to skip); `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network usage report show --output json
eero network usage report set --cadence daily --notification-day 1
```

### `eero network usage report show`

Shows the network's data usage report settings, such as the report cadence and notification day.
The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage report show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage report show
```

### `eero network usage summary`

Shows network-wide data usage over the time window, in `hourly` or `daily` buckets. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage summary [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage summary --cadence daily
eero network usage summary --cadence hourly --start 2026-09-21T00:00:00Z --end 2026-09-22T00:00:00Z --timezone Europe/Lisbon
```

### `eero network usage unprofiled`

Shows data usage for devices that don't belong to any profile, per device, over the time window. With `--summary`, it shows one summary for all of them instead. The response is shown as returned by the API. In `table`, `list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero network usage unprofiled [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--summary` | flag | — | Show one summary for all unprofiled devices instead of the per-device list. |
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-09-01T00:00:00Z`. The trailing `Z` is required. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window, in the same format as `--start`. Must be after `--start`. |
| `--cadence` | `hourly` \| `daily` | — | Required. Bucket size of the returned data; also sets the default window. |
| `--timezone` | IANA time zone | not sent | Time zone for the buckets, for example `America/New_York`. Invalid names exit with code 2. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network usage unprofiled --cadence daily
eero network usage unprofiled --summary --cadence daily --output json
```

## Output formats

Every read command on this page honors `--output` (`table`, `list`, `json`, `yaml`, `text`):

| Command | `schema` |
|---|---|
| `eero network usage summary` | `eero.network.usage.summary/v1` |
| `eero network usage breakdown` | `eero.network.usage.breakdown/v1` |
| `eero network usage devices` | `eero.network.usage.devices/v1` |
| `eero network usage device` | `eero.network.usage.device/v1` |
| `eero network usage eeros` | `eero.network.usage.eeros/v1` |
| `eero network usage eero` | `eero.network.usage.eero/v1` |
| `eero network usage profile` | `eero.network.usage.profile/v1` |
| `eero network usage unprofiled` | `eero.network.usage.unprofiled/v1` |
| `eero network usage unprofiled --summary` | `eero.network.usage.unprofiled.summary/v1` |
| `eero network usage report show` | `eero.network.usage.report.show/v1` |

`eero network usage report set` doesn't take a local `--output` option and ignores the global one:
it prints status messages to stderr. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: malformed timestamp or time zone, `--start` not before `--end`, missing `--cadence` or other required option, an API validation error, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown device, eero, or profile | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
