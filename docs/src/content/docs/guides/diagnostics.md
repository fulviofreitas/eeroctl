---
title: Diagnostics
description: Check the health of your Eero network with eeroctl, run and read speed tests, review recent events and notifications, run Eero diagnostics, and export a support bundle.
---

Use these commands when something on the network seems wrong, or to collect data for a health check or a support request. They are read-only except where a tag says otherwise.

## Run a health check

[`eero troubleshoot doctor`](/commands/troubleshoot/#eero-troubleshoot-doctor) runs five checks and prints a summary table:

```bash
eero troubleshoot doctor
```

| Check | What it looks at |
| --- | --- |
| Network Status | Whether the network reports itself online. |
| Mesh Nodes | How many eeros are online. |
| Connected Devices | How many devices are connected. |
| Diagnostics API | Whether the network's diagnostics are reachable. |
| Eero Plus | Whether Eero Plus features are active. |

Each check reports pass, fail, warn, or info. With `--output json`, the data is `{"checks": [{"name", "status", "message"}], "overall": "pass" | "fail"}`, where `overall` is `fail` if any check failed.

:::caution[Check `overall`, not the exit code]
`eero troubleshoot doctor` exits with code 0 even when a check fails. In scripts, read `.data.overall`:

```bash
eero troubleshoot doctor --output json | jq -e '.data.overall == "pass"' > /dev/null \
  || echo "Network health check failed"
```
:::

For a shorter connectivity summary, with the network status, public IP address, ISP, and internet health, run:

```bash
eero troubleshoot connectivity
```

## Run a speed test

[`eero network speedtest run`](/commands/network/speedtest/#eero-network-speedtest-run) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> starts a speed test on the gateway eero. It's a low-risk write and doesn't prompt.

```console
$ eero network speedtest run
Speed test started; results in ~1 min via `eero network speedtest history --limit 1`
```

The command returns as soon as the test starts. Read the results after about a minute:

```bash
eero network speedtest show
eero network speedtest history --limit 5
```

- [`eero network speedtest show`](/commands/network/speedtest/#eero-network-speedtest-show) shows the latest result: download and upload in Mbps, latency in ms, and the test time. It prints `No speed test results available` if there are none. It has no `--output` of its own; write `eero --output json network speedtest show`.
- [`eero network speedtest history`](/commands/network/speedtest/#eero-network-speedtest-history) lists past results. Filter with `--limit`, and with `--start` and `--end` in the `2026-01-01T00:00:00Z` format.

## Review recent events

[`eero network events`](/commands/network/#eero-network-events) lists recent app events for the network, such as eeros going offline or devices joining:

```bash
eero network events --page-size 20
```

Events are paginated. With `--output json`, the envelope's `meta.next_cursor` holds the cursor for the next page; pass it back with `--cursor`:

```bash
cursor=$(eero network events --output json | jq -r '.meta.next_cursor // empty')
[ -n "$cursor" ] && eero network events --cursor "$cursor"
```

[`eero network notifications history`](/commands/network/notifications/#eero-network-notifications-history) pages through notifications the same way, and `eero network notifications unread` shows the unread ones.

## Inspect the radio environment

| Command | Shows |
| --- | --- |
| [`eero network scan`](/commands/network/#eero-network-scan) | The latest channel and neighbor scan. |
| [`eero network channels`](/commands/network/#eero-network-channels) | Wi-Fi channel utilization for a time window (`--start`, `--end`). |
| [`eero eero connections YOUR-EERO-ID`](/commands/eero/#eero-eero-connections) | One eero's connections. |
| [`eero network ouicheck YOUR-EERO-ID`](/commands/network/#eero-network-ouicheck) | An OUI check for one eero. |

## Run Eero diagnostics

[`eero troubleshoot diagnostics run`](/commands/troubleshoot/#eero-troubleshoot-diagnostics-run) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> asks the network to run its own diagnostics. Focus it on one device with `--device`, or pass a `--symptom` identifier. It's a low-risk write and doesn't prompt.

```console
$ eero troubleshoot diagnostics run --device YOUR-DEVICE-ID
Diagnostics run started.
```

## About ping and trace

`eero troubleshoot ping` and `eero troubleshoot trace` take `--target` (`-t`) and `--from`, but the Eero API doesn't offer ping or traceroute. These commands don't send any packets to the target. `ping` returns the network's diagnostics data, and `trace` returns its routing data, together with a note. For routing data, use [`eero network routing`](/commands/network/#eero-network-routing) instead.

:::note
`ping` and `trace` also print a yellow note on stdout before the data, even with `--output json`, so their stdout isn't valid JSON. Don't parse it.
:::

## Export a support bundle

[`eero network support bundle export`](/commands/network/support/#eero-network-support-bundle-export) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> saves the network's support data and diagnostics to a JSON file. `--out` (short form `-o`) is the file path:

```bash
eero network support bundle export --out eero-support.json
```

It asks for Y/N confirmation (skip it with `-f`) and overwrites the file if it exists. To view the same support data without saving it, run `eero network support show`.

:::caution[Review before you share]
The bundle contains the raw API responses, which can include network names, IP and MAC addresses, and other details about your home. Review it before you send it to anyone.
:::

## Related pages

- [Troubleshooting](/troubleshooting/): fixes for eeroctl errors
- [`eero troubleshoot` command reference](/commands/troubleshoot/)
- [Recipes](/guides/recipes/)
