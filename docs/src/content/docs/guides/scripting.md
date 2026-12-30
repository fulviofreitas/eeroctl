---
title: Scripting and automation
description: Use eeroctl in shell scripts, cron jobs, and CI with JSON output, jq, fixed exit codes, --non-interactive, EEROCTL_SESSION_TOKEN, --quiet, and meta.warnings.
---

eeroctl is designed to be called from scripts. Data goes to stdout in a stable envelope, everything for people goes to stderr, prompts can be turned into failures, and every failure has a fixed exit code.

## A safe default invocation

Start every scripted call with these global options, directly after `eero`:

```bash
eero --non-interactive --output json COMMAND
```

- `--output json` prints the data as a JSON envelope on stdout.
- `--non-interactive` makes a command fail with exit code 8 instead of waiting for input that never comes.

To set them once for a whole script, export the matching variables:

```bash
export EEROCTL_NON_INTERACTIVE=1
export EEROCTL_OUTPUT=json
```

## Read the JSON envelope

JSON and YAML output use the same envelope. A few commands implement only `json`, so prefer it in scripts; see [Output formats](/reference/output-formats/#json-and-yaml).

The envelope looks like this:

```json
{
  "schema": "eero.eero.list/v1",
  "data": [ ... ],
  "meta": {
    "timestamp": "2026-01-01T12:00:00.123456Z",
    "network_id": "YOUR-NETWORK-ID",
    "warnings": []
  }
}
```

| Field | Use it to |
| --- | --- |
| `schema` | Check that you're reading the shape you expect. The ID is `eero.<noun>.<verb>/v<N>`; the version increases when the shape of `data` changes. |
| `data` | Read the result: an object for one item, a list for several. |
| `meta.network_id` | Confirm which network the command acted on. |
| `meta.warnings` | Detect unverified writes. See [Warnings in scripts](#warnings-in-scripts). |
| `meta.next_cursor` | Fetch the next page, on paginated commands such as `eero network events`. |

See the [output formats reference](/reference/output-formats/) for the full contract.

## jq examples

List the names of offline eeros:

```bash
eero -o json eero list | jq -r '.data[] | select(.status != "green") | .name'
```

Count connected devices:

```bash
eero -o json device list | jq '[.data[] | select(.connected)] | length'
```

Find a device's ID by MAC address:

```bash
eero -o json device list \
  | jq -r --arg mac "00:00:5e:00:53:01" '.data[] | select(.mac == $mac) | .id'
```

List paused profiles:

```bash
eero -o json profile list | jq -r '.data[] | select(.paused) | .name'
```

Fail a script if the schema isn't the one it was written for:

```bash
out=$(eero -o json network list)
jq -e '.schema == "eero.network.list/v1"' <<<"$out" > /dev/null || exit 1
```

:::note[Empty results]
In `json`, and in `yaml` where the command supports it, a read with no results still prints the envelope, with empty or `null` `data`. For example, `eero -o json device list` returns `"data": []`.
:::

## Use exit codes

Every eeroctl failure maps to a fixed exit code. The ones scripts handle most often:

| Code | Meaning | Typical response |
| --- | --- | --- |
| 0 | Success. | Continue. |
| 2 | Usage error: bad option, missing argument, invalid value. | Fix the command. Don't retry. |
| 3 | Not signed in, or the session expired. | Sign in again or refresh `EEROCTL_SESSION_TOKEN`. |
| 4 | Permission denied. | The account lacks the role for this action. |
| 5 | Not found. | Check the ID or name. |
| 7 | Request timed out. | Retry later. |
| 8 | Confirmation required and `--non-interactive` was set. | Nothing changed. Add `--force` only if the change is intended. |
| 11 | Needs Eero Plus. | Skip the step. |
| 14 | Couldn't reach the Eero API. | Retry later. |

See the [exit codes reference](/reference/exit-codes/) for every code and what triggers it.

```bash title="check-eeros.sh"
#!/usr/bin/env bash
set -u

out=$(eero --non-interactive -o json eero list)
status=$?

case $status in
  0)  jq -r '.data[] | "\(.name)\t\(.status)"' <<<"$out" ;;
  3)  echo "Not signed in; run: eero auth login" >&2; exit 1 ;;
  7|14) echo "Eero API unreachable; try again later" >&2; exit 75 ;;
  *)  echo "eero failed with exit code $status" >&2; exit 1 ;;
esac
```

Error messages go to stderr as plain text, in every output format; errors aren't wrapped in a JSON envelope. (The one exception is `eero network members invites`, which prints `{"error": "not_permitted", ...}` as its data and exits with code 4.) On failure, stdout is usually empty, so don't parse it; read the exit code. `eero troubleshoot doctor` is different: it prints its results and then exits with code 1 if a check failed.

To check the session before a batch of commands, use `eero auth status --check`, which exits with code 3 if the session is missing or rejected.

## Make writes from a script

A write that needs confirmation exits with code 8 under `--non-interactive`. Add `--force` only when your script has decided that the change should happen:

```bash
eero --non-interactive device pause YOUR-DEVICE-ID --force
```

:::danger[Mesh restarts]
`--force` also skips the `REBOOT` prompt for writes that [restart the mesh](/guides/network-settings/#commands-that-restart-the-mesh). Don't automate those without a person deciding when the network can go down.
:::

Most settings writes read the current value first, and skip the write with exit code 0 when it already matches. Some commands always write, and each of those restarts the mesh every time it runs, including `eero network dns caching`, `eero network dhcp set`, and `eero network reboot`. Before you apply a setting on every run, check whether its command skips unchanged writes; see [Writes that change nothing](/guides/safety/#writes-that-change-nothing) for the commands that always write.

## Warnings in scripts

Some writes haven't been verified against a live network. When eero-api flags one while it runs, eeroctl:

- Prints ``note: unverified write (OPERATION); verify with `READ-COMMAND` `` once on stderr.
- Adds the same text to `meta.warnings` in JSON and YAML output.

Check `meta.warnings` after a write and run the suggested read command to confirm the change:

```bash
eero -o json network sqm show | jq '.data'
```

`--quiet` hides the stderr note; `meta.warnings` is always filled.

## Keep the output quiet

`--quiet` (`-q`) hides output meant for people on stdout, including success messages and table output, so always pair it with `--output json`, `yaml`, or `list`:

```bash
eero --quiet -o json device list > devices.json
```

On stderr, `--quiet` hides only the `EEROCTL_FORCE` note and the ``note: unverified write (…)`` line. These stderr messages still print:

- Write results: `Write accepted.`, `Already configured as requested; no change made.`, and `Write was not applied.`
- Some command-specific results, such as `NAT port randomization enabled.`
- The mesh-restart warning and the `This write has not been verified…` note that appear before a confirmation prompt.
- Error messages.

To keep a script's log clean, redirect stderr to a file, for example `2>>eero.log`, rather than relying on `--quiet`.

## Authenticate without a keyring

On servers and in CI, set `EEROCTL_SESSION_TOKEN` instead of running `eero auth login`. eeroctl keeps the session in memory and writes nothing to the keyring or the cookie file. See [Use a session token in CI](/configure/authentication/#use-a-session-token-in-ci) and the [CI example](/configure/environment-variables/#example-run-eeroctl-in-ci).

## Retry reads

Pass `--get-retries N` (or set `EEROCTL_GET_RETRIES`) to retry read requests up to N extra times after a transport error or a 5xx response. Writes are never retried, so a failed write can't be applied twice.

```bash
eero --get-retries 3 -o json network show
```

## Related pages

- [Recipes](/guides/recipes/)
- [Output formats reference](/reference/output-formats/)
- [Exit codes reference](/reference/exit-codes/)
- [Use with AI agents](/project/ai-agents/)
