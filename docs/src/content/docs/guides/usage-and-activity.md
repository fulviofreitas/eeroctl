---
title: Usage and activity
description: Read data usage for the network, devices, eeros, and profiles, and Eero Plus activity insights, with eeroctl's time-window options (--start, --end, --cadence, and --timezone).
---

eeroctl reads two kinds of historical data:

- **Data usage**, with [`eero network usage`](/commands/network/usage/): how much data the network, each device, each eero, and each profile transferred.
- **Activity insights**, with [`eero activity`](/commands/activity/): what was inspected, blocked, or ad-blocked by Eero Plus security features. Activity needs an active Eero Plus subscription.

## Time windows

Most usage and activity commands share the same time-window options:

| Option | Format | Default |
| --- | --- | --- |
| `--start` | ISO 8601 in UTC with a trailing `Z`, for example `2026-01-01T00:00:00Z` | `--end` minus 24 hours for `hourly`, or minus 7 days otherwise |
| `--end` | Same format as `--start` | Now |
| `--cadence` | `hourly` or `daily` | Required on most commands |
| `--timezone` | IANA time zone name, for example `America/New_York` (usage commands only) | UTC |

eeroctl validates the values before it calls the API. A timestamp without the trailing `Z`, a date without a time, an explicit offset such as `+00:00`, an unknown time zone, or a `--start` that isn't before `--end` is a usage error (exit code 2):

```console
$ eero network usage summary --cadence daily --start 2026-01-01
Usage: eero network usage summary [OPTIONS]
Try 'eero network usage summary --help' for help.

Error: Invalid value for '--start': '2026-01-01' is not a valid ISO-8601 UTC timestamp; expected format YYYY-MM-DDTHH:MM:SSZ (trailing 'Z' required, no explicit UTC offset).
```

:::note
`eero activity history` and `eero activity categories` are different: they take plain ISO 8601 dates such as `2026-01-01`, and require both `--start` and `--end`. Their `--cadence` option lists `weekly` as a choice, but eero-api accepts only `daily` and `hourly`, so `--cadence weekly` fails with a validation error (exit code 2).
:::

## Data usage

Show network-wide usage for the last seven days, one value per day:

```bash
eero network usage summary --cadence daily
```

Show hourly usage for one day, in your local time zone:

```bash
eero network usage summary --cadence hourly \
  --start 2026-01-01T00:00:00Z --end 2026-01-02T00:00:00Z \
  --timezone America/New_York
```

| Command | What it shows | `--cadence` |
| --- | --- | --- |
| [`eero network usage summary`](/commands/network/usage/#eero-network-usage-summary) | Network-wide usage. | Required |
| [`eero network usage breakdown`](/commands/network/usage/#eero-network-usage-breakdown) | Usage breakdown. | Optional |
| [`eero network usage devices`](/commands/network/usage/#eero-network-usage-devices) | Usage per device. Add `--profile` to limit it to one profile's devices. | Optional |
| [`eero network usage device DEVICE_MAC`](/commands/network/usage/#eero-network-usage-device) | One device, by MAC address. | Required |
| [`eero network usage eeros`](/commands/network/usage/#eero-network-usage-eeros) | Usage per eero. | Required |
| [`eero network usage eero EERO_ID`](/commands/network/usage/#eero-network-usage-eero) | One eero, by ID. | Required |
| [`eero network usage profile PROFILE_ID`](/commands/network/usage/#eero-network-usage-profile) | One profile, by ID. | Required |
| [`eero network usage unprofiled`](/commands/network/usage/#eero-network-usage-unprofiled) | Devices that aren't in any profile. | Required |

`eero network usage eero` and `eero network usage profile` take a bare ID, not a name. Get IDs from `eero eero list` and `eero profile list`:

```bash
eero network usage device 00:00:5e:00:53:01 --cadence daily --output json
eero network usage profile YOUR-PROFILE-ID --cadence daily
```

### Usage report settings

Read and change the data usage report the Eero app sends you:

```bash
eero network usage report show
eero network usage report set --cadence daily --notification-day DAY
```

[`eero network usage report set`](/commands/network/usage/#eero-network-usage-report-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> replaces the whole setting, so both `--cadence` and `--notification-day` are required. eeroctl passes the `--notification-day` value to the API unchanged; read the current value with `eero network usage report show` and use the same format.

## Activity insights (Eero Plus)

Activity commands report what Eero Plus security features saw. Each needs an `--insight-type`:

| Insight type | Meaning |
| --- | --- |
| `inspected` | Traffic that was inspected. |
| `blocked` | Traffic that was blocked. |
| `adblock` | Ads that were blocked. |

Show per-device insights for the last day, hour by hour:

```bash
eero activity devices --cadence hourly --insight-type blocked
```

| Command | What it shows |
| --- | --- |
| [`eero activity devices`](/commands/activity/#eero-activity-devices) | Insights per device. |
| [`eero activity device DEVICE_IDENTIFIER`](/commands/activity/#eero-activity-device) | One device, by ID, MAC address, or name. |
| [`eero activity profiles`](/commands/activity/#eero-activity-profiles) | Insights per profile. |
| [`eero activity profile PROFILE_IDENTIFIER`](/commands/activity/#eero-activity-profile) | One profile, by ID or name. Add `--devices` for its devices instead. |
| [`eero activity history`](/commands/activity/#eero-activity-history) | Network activity over time. |
| [`eero activity categories`](/commands/activity/#eero-activity-categories) | Blocked traffic by category. |

`eero activity devices`, `device`, `profiles`, and `profile` require `--cadence hourly|daily` and `--insight-type`, and use the `Z` time window above.

`eero activity history` and `eero activity categories` require `--start` and `--end` as plain dates, and default to `--cadence daily`. `eero activity history` also takes `--insight-type`, which defaults to `inspected`; `eero activity categories` has no `--insight-type` option. Use `daily` or `hourly` for `--cadence`; `weekly` fails with exit code 2.

```bash
eero activity history --start 2026-01-01 --end 2026-01-08
eero activity categories --start 2026-01-01 --end 2026-01-31 --cadence daily
```

If the network has no active Eero Plus subscription, activity commands exit with code 11 and print a message that the feature requires Eero Plus. Check the subscription with `eero network premium`.

## Related pages

- [`eero network usage` command reference](/commands/network/usage/)
- [`eero activity` command reference](/commands/activity/)
- [Recipes](/guides/recipes/)
