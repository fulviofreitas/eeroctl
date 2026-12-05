---
title: Recipes
description: Ready-to-adapt eeroctl recipes for common tasks, including logging speed tests, alerting on offline eeros, exporting a device inventory, scheduling profile pauses, and changing DNS safely.
---

Each recipe states a goal, gives the commands, and notes what to watch for. Replace the placeholders, such as `YOUR-NETWORK-ID`, with your own values. All recipes assume you're signed in, or that `EEROCTL_SESSION_TOKEN` is set; see [Authentication](/configure/authentication/).

## Log a speed test every hour

**Goal:** Keep a CSV history of download speed, upload speed, and latency.

```bash title="speedtest-log.sh"
#!/usr/bin/env bash
set -euo pipefail

eero --non-interactive --quiet network speedtest run
sleep 90
eero --non-interactive -o json network speedtest show \
  | jq -r '.data | [.date, .down.value, .up.value, .latency.value] | @csv' \
  >> "$HOME/eero-speedtest.csv"
```

```bash title="crontab"
0 * * * * /path/to/speedtest-log.sh
```

**Notes:**

- `eero network speedtest run` returns as soon as the test starts; the 90-second wait gives the eero time to finish.
- `eero network speedtest show` has no `--output` of its own, so `-o json` goes before `network`.
- A speed test is a low-risk write, so it doesn't need `--force`.

## Alert when an eero goes offline

**Goal:** Exit non-zero, and print the eero's name, when any eero isn't online.

```bash title="check-mesh.sh"
#!/usr/bin/env bash
offline=$(eero --non-interactive -o json eero list \
  | jq -r '.data[] | select(.status != "green") | .name')

if [ -n "$offline" ]; then
  echo "Offline eeros: $offline" >&2
  exit 1
fi
```

**Notes:**

- Run it from cron and connect the exit code to your alerting tool.
- For a broader check, use `eero troubleshoot doctor --output json` and test `.data.overall`; see [Diagnostics](/guides/diagnostics/#run-a-health-check).

## Export a device inventory

**Goal:** Save every known device as a CSV file.

```bash
eero --non-interactive -o json device list \
  | jq -r '["name","mac","ip","connected","eero","profile"],
           (.data[] | [.display_name, .mac, .ip, .connected, .source_location, .profile_name])
           | @csv' \
  > devices.csv
```

**Notes:**

- The list includes devices that aren't connected now; filter with `select(.connected)` if you only want current ones.
- An empty network prints `No devices found` instead of JSON, so `jq` fails. Check the exit status of the pipeline in scripts.

## Find which eero a device is connected to

**Goal:** Answer "which room is this laptop in?"

```bash
eero -o json device show 00:00:5e:00:53:01 \
  | jq -r '.data | "\(.display_name) is on \(.source_location) (\(.frequency // "wired"))"'
```

**Notes:**

- `source_location` is the location label of the eero the device connects through. Set labels with `eero eero location set`.

## Pause a profile at bedtime from cron

**Goal:** Pause the "Kids" profile at 21:00 and resume it at 07:00, even if the Eero app schedule is off.

```bash title="crontab"
0 21 * * * eero --non-interactive profile pause "Kids" --force
0 7  * * * eero --non-interactive profile unpause "Kids" --force
```

**Notes:**

- Both are medium-risk writes, so they need `--force` under `--non-interactive`.
- To let the network enforce the schedule itself, use `eero profile schedule set "Kids" --start 21:00 --end 07:00` instead. See [Profiles and schedules](/guides/profiles-and-schedules/#set-a-bedtime-schedule).

## Turn the guest network on for an event

**Goal:** Set a guest network name and password for the evening, and turn it off afterwards.

```bash
eero network guest set --name "Party Wi-Fi" --password "YOUR-GUEST-PASSWORD"
# later
eero network guest disable
```

**Notes:**

- `eero network guest set` turns the guest network on as well as setting its name and password.
- Guest commands disconnect guest devices but don't restart the mesh.
- To keep the password out of your shell history, use `eero network guest password set` with no `--password`; it prompts with hidden input.

## Turn every LED off

**Goal:** Turn off the status lights on every eero, for example in bedrooms.

```bash
eero -o json eero list | jq -r '.data[].id' | while read -r id; do
  eero eero led off "$id"
done
```

**Notes:**

- LED commands are low-risk writes and don't prompt.
- Pass IDs, not names, so eeros with the same name don't collide.

## Change DNS provider safely

**Goal:** Switch to a DNS provider your network offers, with one planned mesh restart.

1. List the providers your network offers, and record the current settings:

   ```bash
   eero network dns providers
   eero -o json network dns show > dns-before.json
   ```

2. Apply the change at a quiet time, and type `REBOOT` when asked:

   ```bash
   eero network dns mode set PROVIDER-NAME
   ```

3. Wait a few minutes for the mesh to restart, and then check:

   ```bash
   eero network dns show
   ```

**Notes:**

- Every DNS change restarts the mesh. If DNS already matches, `eero network dns mode set` changes nothing and doesn't restart.
- To go back, re-apply the mode recorded in `dns-before.json` with `eero network dns mode set`, which also restarts the mesh. `eero network dns clear` restores the earlier state only if that state was automatic DNS.

## Check for firmware updates without installing them

**Goal:** Know when an update is waiting, without restarting anything.

```bash
eero -o json eero list \
  | jq -r '.data[] | select(.update_available) | "\(.name) has an update available"'
```

**Notes:**

- `eero eero updates apply` installs the update now and restarts the mesh. Prefer setting a nightly update hour with `eero eero updates hour set 3`.

## Report the same data for several networks

**Goal:** Run one command against every network on your account.

```bash
eero -o json network list | jq -r '.data[].id' | while read -r net; do
  echo "== $net"
  eero --network-id "$net" -o json eero list | jq -r '.data[] | "\(.name)\t\(.status)"'
done
```

**Notes:**

- `--network-id` overrides the preferred network for one command and doesn't change `config.json`.
- Networks you administer through Multi-Admin are included; some commands might exit with code 4 on them if your role doesn't allow the action.

## Archive daily data usage

**Goal:** Keep a JSON file per day with the previous day's network usage.

```bash
end=$(date -u +%Y-%m-%dT00:00:00Z)
eero -o json network usage summary --cadence hourly --end "$end" \
  > "usage-$(date -u +%Y-%m-%d).json"
```

**Notes:**

- With `--cadence hourly` and no `--start`, the window is the 24 hours before `--end`.
- `--start` and `--end` must be UTC timestamps that end in `Z`. Add `--timezone` to group hours in your local time.

## Related pages

- [Scripting and automation](/guides/scripting/)
- [Confirmations and safety](/guides/safety/)
- [Command reference](/commands/overview/)
