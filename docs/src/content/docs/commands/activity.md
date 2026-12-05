---
title: "eero activity"
description: "Reference for eero activity: read Eero Plus activity insights (inspected, blocked, and ad-blocked traffic) for the whole network, per device, and per profile over a time window. Requires an Eero Plus subscription."
sidebar:
  label: "activity"
---

The `eero activity` commands read the activity insights that come with Eero Plus: how much traffic
eero inspected, blocked, or ad-blocked, for the whole network or broken down by device or profile,
over a time window you choose. All of them are read-only and require an active Eero Plus
subscription; without one they exit with code 11. For data usage (bytes up and down) rather than
security insights, see [`eero network usage`](/commands/network/usage/). For a walkthrough, see
[Usage and activity](/guides/usage-and-activity/). To find device and profile names or IDs, use
[`eero device list`](/commands/device/#eero-device-list) and
[`eero profile list`](/commands/profile/#eero-profile-list).

## Time windows

The commands take the window in two different ways:

- `history` and `categories` require `--start` and `--end`. The values are passed to the Eero API
  as given, without local validation, for example `2026-01-01` or `2026-01-01T00:00:00Z`.
- `devices`, `device`, `profiles`, and `profile` take optional `--start` and `--end` as ISO-8601
  UTC timestamps with a trailing `Z` (for example `2026-01-01T00:00:00Z`). An invalid timestamp is
  a usage error (exit code 2). `--end` defaults to now; `--start` defaults to 24 hours before
  `--end` for `--cadence hourly` and 7 days before for `--cadence daily`. `--start` must be before
  `--end`, or the command exits with code 2. `--cadence` and `--insight-type` are required.

The insight types are `inspected` (traffic eero inspected), `blocked` (traffic eero blocked), and
`adblock` (ads blocked).

## Commands

| Command | Description |
|---|---|
| [`eero activity categories`](#eero-activity-categories) | Show blocked-traffic insights for the network over a time window. |
| [`eero activity device`](#eero-activity-device) | Show one device's activity insights. |
| [`eero activity devices`](#eero-activity-devices) | Show activity insights for every device on the network. |
| [`eero activity history`](#eero-activity-history) | Show the network's activity insights of one type over a time window. |
| [`eero activity profile`](#eero-activity-profile) | Show one profile's activity insights, or those of its devices. |
| [`eero activity profiles`](#eero-activity-profiles) | Show activity insights for every profile on the network. |

## Reference

### `eero activity categories`

Shows the network's blocked-traffic insights (insight type `blocked`) for the window from `--start`
to `--end`. In table output, it lists each series with its insight type, the sum, and the number of
data points; if the API returns no series, it prints
`No category data available for the given window` and exits with code 0. In `json`, `yaml`, and
`text` output, it renders the full API response.

Without Eero Plus, it prints `This feature requires Eero Plus subscription` and exits with code 11.

```console title="Synopsis"
eero activity categories [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | text | — | Start of the window, ISO 8601 (for example `2026-01-01`). Required. |
| `--end` | text | — | End of the window, ISO 8601 (for example `2026-01-08`). Required. |
| `--cadence` | `hourly` \| `daily` \| `weekly` | `daily` | Bucket size of the data points. eero-api accepts only `hourly` and `daily`, so `weekly` makes the request fail. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity categories --start 2026-01-01 --end 2026-01-08
eero activity categories --start 2026-01-01T00:00:00Z --end 2026-01-02T00:00:00Z --cadence hourly --output json
```

### `eero activity device`

Shows the activity insights of one device for the time window. The command first lists the
network's devices and finds the one matching `DEVICE_IDENTIFIER`: an exact device ID, or a
case-insensitive MAC address, display name, nickname, or host name. If no device matches, it
prints `Device '...' not found` with a hint to run `eero device list`, and exits with code 5.

The response is shown as returned by the Eero API. In `table`, `list`, and `text` output, values
under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the full
payload.

```console title="Synopsis"
eero activity device [OPTIONS] DEVICE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DEVICE_IDENTIFIER` | text | Yes | The device's ID, MAC address, or name. Quote names that contain spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-01-01T00:00:00Z`. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window. |
| `--cadence` | `hourly` \| `daily` | — | Bucket size of the data points. Required. |
| `--insight-type` | `adblock` \| `blocked` \| `inspected` | — | Insight type to read. Required. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity device 00:00:5e:00:53:01 --cadence daily --insight-type blocked
eero activity device "Living Room TV" --cadence hourly --insight-type inspected \
  --start 2026-01-01T00:00:00Z --end 2026-01-02T00:00:00Z
```

### `eero activity devices`

Shows activity insights for every device on the network for the time window. The response is
shown as returned by the Eero API, with sensitive-looking values redacted in `table`, `list`, and
`text` output.

```console title="Synopsis"
eero activity devices [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-01-01T00:00:00Z`. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window. |
| `--cadence` | `hourly` \| `daily` | — | Bucket size of the data points. Required. |
| `--insight-type` | `adblock` \| `blocked` \| `inspected` | — | Insight type to read. Required. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity devices --cadence daily --insight-type adblock
eero activity devices --cadence daily --insight-type inspected --output json
```

### `eero activity history`

Shows the network's activity insights of one type (`inspected` by default) for the window from
`--start` to `--end`. In table output, it lists each series with its insight type, the sum, and
the number of data points; if the API returns no series, it prints
`No activity data available for the given window` and exits with code 0. In `json`, `yaml`, and
`text` output, it renders the full API response.

Without Eero Plus, it prints `This feature requires Eero Plus subscription` and exits with code 11.

```console title="Synopsis"
eero activity history [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | text | — | Start of the window, ISO 8601 (for example `2026-01-01`). Required. |
| `--end` | text | — | End of the window, ISO 8601 (for example `2026-01-08`). Required. |
| `--insight-type` | `adblock` \| `blocked` \| `inspected` | `inspected` | Insight type to read. |
| `--cadence` | `hourly` \| `daily` \| `weekly` | `daily` | Bucket size of the data points. eero-api accepts only `hourly` and `daily`, so `weekly` makes the request fail. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity history --start 2026-01-01 --end 2026-01-08
eero activity history --start 2026-01-01 --end 2026-01-08 --insight-type adblock --output yaml
```

### `eero activity profile`

Shows the activity insights of one profile for the time window, or, with `--devices`, the insights
of each device in that profile. The command first lists the network's profiles and finds the one
matching `PROFILE_IDENTIFIER`: an exact profile ID or a case-insensitive profile name. If no
profile matches, it prints `Profile '...' not found` with a hint to run `eero profile list`, and
exits with code 5.

The response is shown as returned by the Eero API, with sensitive-looking values redacted in
`table`, `list`, and `text` output.

```console title="Synopsis"
eero activity profile [OPTIONS] PROFILE_IDENTIFIER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PROFILE_IDENTIFIER` | text | Yes | The profile's ID or name. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--devices` | flag | — | Show the insights of each device in the profile instead of the profile's own. |
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-01-01T00:00:00Z`. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window. |
| `--cadence` | `hourly` \| `daily` | — | Bucket size of the data points. Required. |
| `--insight-type` | `adblock` \| `blocked` \| `inspected` | — | Insight type to read. Required. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity profile Kids --cadence daily --insight-type blocked
eero activity profile YOUR-PROFILE-ID --devices --cadence hourly --insight-type inspected
```

### `eero activity profiles`

Shows activity insights for every profile on the network for the time window. The response is
shown as returned by the Eero API, with sensitive-looking values redacted in `table`, `list`, and
`text` output.

```console title="Synopsis"
eero activity profiles [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--start` | ISO-8601 UTC timestamp | `--end` minus 24 hours (`hourly`) or 7 days (`daily`) | Start of the window, for example `2026-01-01T00:00:00Z`. |
| `--end` | ISO-8601 UTC timestamp | now | End of the window. |
| `--cadence` | `hourly` \| `daily` | — | Bucket size of the data points. Required. |
| `--insight-type` | `adblock` \| `blocked` \| `inspected` | — | Insight type to read. Required. |

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero activity profiles --cadence daily --insight-type blocked
```

## Output formats

Every command on this page honors `--output` (`table`, `list`, `json`, `yaml`, `text`). For
`history` and `categories`, `list` output shows the same table as `table`. In `json` and `yaml`,
the data is wrapped in the standard envelope with these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero activity history` | `eero.activity.history/v1` |
| `eero activity categories` | `eero.activity.categories/v1` |
| `eero activity devices` | `eero.activity.devices/v1` |
| `eero activity device` | `eero.activity.device/v1` |
| `eero activity profiles` | `eero.activity.profiles/v1` |
| `eero activity profile` | `eero.activity.profile/v1` |
| `eero activity profile --devices` | `eero.activity.profile.devices/v1` |

For `history` and `categories`, the envelope's `data` holds the full API response (including its
own `meta` and `data` keys); for the other commands, it holds the response's `data`. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including an empty window | All |
| `1` | An unexpected or rate-limit error | All |
| `2` | Invalid usage: a missing required option, an invalid timestamp, `--start` not before `--end`, a value the API rejects (such as `--cadence weekly`), or a Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The device or profile wasn't found, or the API reported a missing resource | All; the local lookup applies to `device` and `profile` |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
