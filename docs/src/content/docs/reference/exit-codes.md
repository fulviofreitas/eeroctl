---
title: Exit codes
description: Every eeroctl exit code, what it means, and the errors and situations that trigger it, for handling failures in scripts and automation.
---

eeroctl uses the same exit codes across every command, so scripts can react to a failure without parsing messages. The codes are defined in `src/eeroctl/exit_codes.py`; the mapping from eero-api errors to codes is in `src/eeroctl/errors.py`.

## Summary

| Code | Name | Meaning |
| --- | --- | --- |
| 0 | `SUCCESS` | Operation completed successfully. |
| 1 | `GENERIC_ERROR` | An unexpected error occurred. |
| 2 | `USAGE_ERROR` | Invalid command usage or arguments. |
| 3 | `AUTH_REQUIRED` | Authentication required or session expired. |
| 4 | `FORBIDDEN` | Permission denied for this operation. |
| 5 | `NOT_FOUND` | Requested resource not found. |
| 6 | `CONFLICT` | Operation conflicts with current state. |
| 7 | `TIMEOUT` | Operation timed out. |
| 8 | `SAFETY_RAIL` | Safety confirmation required (use `--force`). |
| 9 | | Reserved. Not used. |
| 10 | `PARTIAL_SUCCESS` | Operation partially completed. Defined for multi-target operations; no current command returns it. |
| 11 | `PREMIUM_REQUIRED` | Feature requires an Eero Plus subscription. |
| 12 | `FEATURE_UNAVAILABLE` | Feature not available on this device or network. |
| 13 | `CLIENT_BLOCKED` | The Eero API rejected requests from this client version. |
| 14 | `NETWORK_ERROR` | Couldn't reach the Eero API. |

## What triggers each code

Messages are printed on stderr. Where a message is shown below, `…` stands for text that comes from the API or from your input. When the API returns an error code, eeroctl appends ` (error code: …)` to the message.

### 0: Success

The command finished. This includes:

- A write that eeroctl skipped because the setting already had the requested value (`Already configured as requested; no change made.`).

### 1: Generic error

- `eero troubleshoot doctor` when `overall` is `fail`. The results are still printed on stdout.
- `eero auth logout` when the API rate-limits the request: `Error: …`, printed on stdout. Other API and network failures don't fail the command; see [`eero auth logout`](/commands/auth/#eero-auth-logout).
- `eero network use` when the API returns the network in an unexpected shape: `Could not verify network …`.
- A write that the API didn't accept: `Write was not applied.`, or a command-specific message such as `Failed to set DNS mode`.
- The API rate-limited the request: `Rate limited. Please wait Ns and try again.`
- An API error with a status code that has no specific mapping: `API error (STATUS): …`. This includes a rate-limit response that eero-api doesn't recognize as one.
- Any other eero-api error: eero-api's own message, followed by `(error code: …)` when the API supplies one.
- An unexpected error that doesn't come from eero-api: `Unexpected error: …`.

### 2: Usage error

- An unknown command or option, a missing argument, or an invalid value. Click prints the usage line, a hint to run `--help`, and `Error: …`.
- An option in the wrong position, such as a global-only option after the subcommand: `No such option: …`.
- A time-window value that isn't an ISO 8601 UTC timestamp ending in `Z`, an unknown `--timezone`, or a `--start` that isn't before `--end`.
- `eero auth status --offline --check`: `--offline and --check cannot be used together`.
- `eero auth login`, `logout`, or `clear` while `EEROCTL_SESSION_TOKEN` is set: `session comes from EEROCTL_SESSION_TOKEN; unset it to manage stored credentials`.
- A malformed `EEROCTL_SESSION_TOKEN` value.
- A command that would prompt for a secret, run with `--non-interactive` and no `--password`: `--password is required when --non-interactive is set`.
- An invalid `--set KEY=VALUE` or `--config-json` value.
- The API rejected the input: `Invalid input for '…': …` or `Invalid request: …`.

### 3: Authentication required

- No session is stored: `Authentication required. Run 'eero auth login' first.`, or `Not authenticated` followed by `Please login first: eero auth login`.
- The API rejected the session (HTTP 401): `Session expired. Run 'eero auth login' to re-authenticate.`
- `eero auth status --check` when you aren't signed in or the session is invalid.
- `eero auth login` after three wrong verification codes: `Too many failed attempts`.
- `eero auth login` couldn't request a verification code, for example because the email address or phone number was rejected.

Fix: run [`eero auth login`](/commands/auth/#eero-auth-login), or refresh `EEROCTL_SESSION_TOKEN`.

### 4: Forbidden

- Your account doesn't have permission for the action (HTTP 403): `Permission denied: …`. This is common for admin accounts on actions only the owner can take.
- `eero network members invites` on an account that can't view invites: `Not permitted for this account.`

### 5: Not found

- The device, eero, or profile you named doesn't match any item: for example `Device '…' not found`, followed by a hint such as `Try: eero device list`.
- The API reports that the resource doesn't exist (HTTP 404): `Resource not found: …` or `… '…' not found`.

### 6: Conflict

- The API reports a conflict with the current state (HTTP 409): `Conflict: …`.
- [`eero profile dns filters set`](/commands/profile/#eero-profile-dns-filters-set) when the API accepted the change but a filter didn't change on read-back, which happens when the network's DNS policies are off.

### 7: Timeout

- A request timed out: `Request timed out. Check your connection and try again.`

Safe to retry for reads. For writes, read the setting first: the change might have applied.

### 8: Safety rail

Nothing was changed, because a confirmation was needed and not given:

- `--non-interactive` without `--force` on a write that asks for confirmation: `Operation '…' on '…' requires confirmation. Use --force to proceed in non-interactive mode.`
- `eero auth clear` with `--non-interactive` and without `--force`: `Clearing auth data requires confirmation. Use --force in non-interactive mode.`
- You answered N at a Y/N prompt: `Operation cancelled by user.`
- You answered N at the `eero auth clear` prompt: `Cancelled`.
- You typed the wrong phrase: `Confirmation phrase mismatch. Expected 'REBOOT'.`

See [Confirmations and safety](/guides/safety/).

### 11: Premium required

- The feature needs an Eero Plus subscription: `… requires Eero Plus subscription`. Common with `eero activity` commands, app blocking, and content filters.

### 12: Feature unavailable

- The feature isn't available on this eero model or network. For example, nightlight commands on an eero that isn't a Beacon print `Nightlight is only available on Eero Beacon devices`.

### 13: Client blocked

- The Eero API refused this version of the client: `This client version is blocked by the API: …`. Upgrade eeroctl; see [Installation](/installation/#upgrade).

### 14: Network error

- eeroctl couldn't reach the Eero API, for example because of a DNS failure, an unreachable host, or a reset connection: `Network error: could not reach the eero API`.

Safe to retry for reads. `--get-retries` retries reads automatically.

## Related pages

- [Scripting and automation](/guides/scripting/#use-exit-codes)
- [Troubleshooting](/troubleshooting/)
- [Output formats](/reference/output-formats/#errors)
