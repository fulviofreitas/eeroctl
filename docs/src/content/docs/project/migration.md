---
title: Migration guide
description: What changed in eeroctl 3.0.0 and later releases, including 4.0.0, that affects how you run or script it, such as removed and renamed commands, confirmation tiers, exit codes, output, environment variable names, credential storage, and how to roll back to 2.21.8.
---

eeroctl 3.0.0 moved from eero-api 6 to [eero-api](https://eero-api-docs.pages.dev/) 8. The SDK changed how it signs in, how it stores credentials, which API calls exist, and how errors are classified. Most of that is invisible day to day; this page lists everything that isn't, plus the changes in later releases, including 4.0.0, that affect scripts.

## Who is affected

| If you… | Read |
| --- | --- |
| Run eeroctl interactively | [Behavior changes](#behavior-changes) and [Credentials](#credentials) |
| Parse `eero auth status` output | [`auth status`](#auth-status-uses-schema-eeroauthstatusv2) |
| Branch on exit codes | [Exit codes](#exit-codes) |
| Set `EERO_*` environment variables | [Environment variables](#environment-variables) |
| Run security, DHCP, or other settings writes with `--force` unattended | [Settings writes ask for `REBOOT`](#settings-writes-ask-for-reboot) |
| Use `eero network sqm set` | [Removed commands](#removed-commands) |
| Use `eero network guest set --password` | [Guest network password](#guest-network-password-has-its-own-commands) |
| Use `eero eero nightlight schedule --on-time` or `--off-time` | [Nightlight schedule flags](#nightlight-schedule-flags-are-renamed) |
| Script `network sqm`, `profile schedule`, `profile dns filters`, `network power-saving schedules`, or `network list` | [Changes in 3.7.0 and 3.8.0](#changes-in-370-and-380) |
| Script `troubleshoot doctor`, `network use`, `auth` commands, `updates check`, or reads that can return no results | [Changes in 4.0.0](#changes-in-400) |
| Share the machine with another eero-api 8 program | [Credentials](#credentials) |

## Removed commands

| Command | Why | What to do |
| --- | --- | --- |
| `eero network sqm set --upload … --download …` | The Eero API has no SQM bandwidth settings, and eero-api 8 removed the calls with no replacement. | Nothing to migrate to. `eero network sqm show`, `enable`, and `disable` remain. The old command is now a usage error (exit code 2). |

## Renamed and changed commands

### Guest network password has its own commands

- `eero network guest set --name … --password …` still works. It sets the name and the password.
- New: [`eero network guest password set`](/commands/network/guest/#eero-network-guest-password-set) and [`eero network guest password clear`](/commands/network/guest/#eero-network-guest-password-clear). Prefer them in new scripts. When you omit `--password`, eeroctl asks for it with hidden, confirmed input. Both ask for Y/N confirmation, because guest devices disconnect.
- `eero network guest enable` never accepted `--name` or `--password`. An old wiki example that showed them was wrong.

### Passwords are prompted for after confirmation

`eero network password set`, `eero network guest password set`, and `eero eero pppoe set` ask for the secret only after you confirm the write, so declining never asks for the password. With `--non-interactive` and no `--password`, they exit with code 2 before any prompt: `--password is required when --non-interactive is set`.

### Nightlight schedule flags are renamed

[`eero eero nightlight schedule`](/commands/eero/#eero-eero-nightlight-schedule) needs exactly one of these. None, or more than one, is a usage error (exit code 2).

| 2.x | 3.x |
| --- | --- |
| `--on-time HH:MM --off-time HH:MM` | `--on HH:MM --off HH:MM` (both together) |
| | `--disable`: turn the schedule off |
| | `--schedule-json '{…}'`: a raw JSON object sent to the API unchanged |

The success message is now `Nightlight schedule updated.` Nightlight writes haven't been verified against a live Beacon, so they print the unverified-write note.

### `network backup status` shows different content

`eero network backup status` now shows the cellular backup usage and events together. Structured output is `{"usage": …, "events": …}` with schema `eero.network.backup.status/v1`. `eero network backup show` reads the backup internet settings directly.

### Profile schedules are a list of entries

- `eero profile schedule show` returns a list of schedule entries (`name`, `days`, `start`, `end`, `enabled`) instead of one schedule object. Structured output is `{"schedules": [...]}` with schema `eero.profile.schedule.show/v1`.
- `eero profile schedule set PROFILE --start HH:MM --end HH:MM [--days …]` manages the entry named "Bedtime": it creates it, changes it, or does nothing when it already matches. `--days` defaults to every day.
- New: `eero profile schedule delete PROFILE SCHEDULE_ID` removes one entry. The ID is shown by `schedule show`.
- `eero profile schedule clear` reports success only when every entry was removed.

### `auth status` uses schema `eero.auth.status/v2`

Session validity no longer comes from a local expiry date. `eero auth status` makes one live API call to confirm the stored session works. See [Check the session](/configure/authentication/#check-the-session) for the full output.

- **JSON and YAML:** new fields `session_valid`, `auth_method`, and `storage` (`keyring.present`, `cookie_file.path`, `present`, `schema_version`, and `legacy_backup_present`). `account` is unchanged, and is `null` unless the live check succeeded.
- **Table:** the `Status` row reads `Valid`, `Stored, not verified`, `Invalid`, or `Not authenticated`. The `Session Expiry` row is gone; `Credential Schema` and `Legacy Backup` rows are new.
- **List** (a breaking change for scripts): `session_expiry` is removed; `schema_version` and `legacy_backup` are added; `status` is one of `valid`, `stored_not_verified`, `invalid`, or `not_authenticated`.
- **New flags:** `--offline` skips the API call, and `--check` exits with code 3 when you aren't signed in or the session is invalid. The output is still printed. The two flags can't be combined (exit code 2).

## Behavior changes

### Settings writes ask for REBOOT

Settings writes that restart the mesh now work the way DNS writes always did:

- `eero network security wpa3|band-steering|upnp|ipv6 enable|disable` moved from a Y/N prompt to a typed `REBOOT` phrase.
- New mesh-restarting commands start at that level: `eero network security mlo set`, `eero network dhcp set`, `connection-mode set`, `nat-randomization enable|disable`, `eero network reboot`, and `eero eero updates apply`. Later 3.x releases added more; see the [full list](/guides/network-settings/#commands-that-restart-the-mesh).
- Every mesh-restarting write prints the restart warning on stderr, even with `--force`. Scripts that pass `--force` keep working and see one extra stderr line.
- Before writing, eeroctl reads the current value and skips the write when it already matches: `Already configured as requested; no change made.` and exit code 0. `--force` writes anyway, except on SQM. The DHCP writes, `eero network reboot`, and `eero eero updates apply` have nothing to compare and always write. In the current release, these also always write: `eero network dns caching enable|disable`, `eero network wan multistaticip set`, `eero network wan secondary set`, `eero network subnets set|delete`, and `eero device wan-access`. See [Writes that change nothing](/guides/safety/#writes-that-change-nothing).

See [Confirmations and safety](/guides/safety/).

### Unverified writes carry a note

eero-api 8 marks each write as verified against a live network or not. For an unverified write, eeroctl:

- Prints `This write has not been verified against a live network by the SDK; check the result with READ-COMMAND.` before the prompt, even with `--force`.
- Prints ``note: unverified write (OPERATION); verify with `READ-COMMAND` `` on stderr when the request is sent, instead of eero-api's raw warning log line.
- Adds the same note to `meta.warnings` in JSON and YAML output.
- Hides the stderr note under `--quiet` (`meta.warnings` keeps it), and shows the raw log line under `--debug`.

See [Verified writes](#verified-writes) for which writes are verified.

### EEROCTL_FORCE disables every prompt, and says so

`EEROCTL_FORCE=1` skips confirmation at every level, including `REBOOT`, `DISCONNECT`, and `DELETE`, the same as `--force`. Whenever force comes from the environment, eeroctl prints `note: confirmation prompts disabled by EEROCTL_FORCE` on stderr, on reads as well as writes. `--quiet` hides it. Set the variable per job or per command, never in a shell profile.

### LED commands apply

`eero eero led on`, `off`, and `brightness` now reach an endpoint that changes the LED; on 2.x the call succeeded without changing anything. `led brightness` rejects values outside 0–100 before sending a request, and, like `on` and `off`, skips the write when the value already matches.

### `speedtest run` starts a test and returns

`eero network speedtest run` prints ``Speed test started; results in ~1 min via `eero network speedtest history --limit 1` `` and returns; it doesn't wait for the result. `eero network speedtest show` shows the latest result, and `history` also accepts `--start` and `--end`.

### `network guest show` reads the guest network directly

Output fields are unchanged. The password is always shown as `********`, in every format including JSON and YAML.

### Missing optional features aren't errors

`eero network wan multistaticip show` and `eero eero support` exit with code 0, print a "not configured" or "unavailable" line, and return `data: null` in structured output when the network or eero doesn't have the feature. Exit code 5 is kept for an ID that doesn't exist.

### Generic output masks sensitive keys

Commands whose response shape the API doesn't document print through a generic renderer. In table, list, and text output, it replaces the value of any key that contains a sensitive word, such as `password`, `token`, `secret`, `key`, `session`, `auth`, `email`, or `phone`, with `<redacted>`. JSON and YAML aren't masked, except for passwords, tokens, and secrets in a few commands. See [Redaction](/reference/output-formats/#redaction).

### IDs, paths, and URLs pass through unchanged

ID arguments accept a bare ID, a host-relative API path, or a full API URL, as printed in structured output.

- An argument that starts with `/`, `http://`, or `https://`, or contains `/`, is passed to eero-api unchanged and validated there. A malformed one exits with code 2: `Invalid input for '…': …`.
- Anything else (names, serial numbers, MAC addresses, numeric IDs) is matched against the list as before. No match exits with code 5.

A name that contains `/` must be addressed by ID, serial number, or MAC address instead.

### Error messages

- eero-api errors print the SDK's message, plus ` (error code: …)` when the API supplied one. Response bodies are never printed.
- `eero auth login` reports a rejected email address or phone number as an authentication failure (exit code 3).

## Exit codes

| Code | Meaning | Change from 2.x |
| --- | --- | --- |
| 1 | Generic error, including rate limiting (HTTP 429) | Changed: rate limiting was 7. |
| 3 | Authentication required, from every command | Changed: some commands exited 1 when you weren't signed in. |
| 7 | Timeout only | Changed: no longer covers rate limiting. |
| 11 | Eero Plus required | Existed, now documented. |
| 12 | Feature unavailable | Existed, now documented. |
| 13 | Client version blocked by the API | New. |
| 14 | Couldn't reach the Eero API | New. |

Codes 0, 2, 4, 5, 6, 8, 9 (reserved), and 10 are unchanged. A script can now tell "retry now" (7) from "wait" (1 with a `Rate limited` message), "network down" (14), and "stop" (13). See the [exit codes reference](/reference/exit-codes/).

## Environment variables

3.x reads one prefix, `EEROCTL_`, for every global option. Precedence is flag, then environment, then `config.json`, then the default. See the [environment variables reference](/reference/environment-variables/).

New in 3.0.0: `EEROCTL_ACCEPT_LANGUAGE`, `EEROCTL_GET_RETRIES`, `EEROCTL_NO_LEGACY_COOKIE`, `EEROCTL_CONFIG_DIR`, and `EEROCTL_SESSION_TOKEN`.

The 2.x documentation listed three variables that no release ever read. Use the new names:

| Old name (never worked) | 3.x name |
| --- | --- |
| `EERO_CONFIG_DIR` | `EEROCTL_CONFIG_DIR` |
| `EERO_SESSION_TOKEN` | `EEROCTL_SESSION_TOKEN` |
| `EERO_NETWORK_ID` | `EEROCTL_NETWORK_ID` |

## Credentials

eero-api 8 changed the credential record and where it's kept. You don't need to sign in again: the change happens on the first 3.x command that contacts the API.

| `auth_method` | Before 3.0.0 | On 3.x |
| --- | --- | --- |
| `keyring` (default) | A keyring record and `cookies.json` | The keyring record only, under service `eero-api` and account `auth-tokens`. On first use, eero-api moves a file-only session into the keyring, checks it, and deletes `cookies.json`. |
| `cookie_file` | `cookies.json` in the old format | `cookies.json` rewritten in the new format, with permissions `0600` |

- The session no longer has a local expiry date or a refresh token.
- `eero auth status` shows both locations, so you can see where the session went.
- The keyring record belongs to eero-api, so other eero-api 8 programs on the machine read and rewrite the same record. Older eero-api versions treat the new record as expired.

### Legacy credential backup

Before eero-api converts an old-format `cookies.json`, eeroctl copies it once to `cookies.json.pre-v8.bak` with permissions `0600`. It's never overwritten and isn't created for files already in the new format. It exists so that a rollback keeps your session. It contains the session token in plain text; delete it once you're settled on 3.x.

- `eero auth clear` and `eero auth logout` delete it and print `removed pre-v8 credential backup` on stderr. `logout` deletes it even when there's no session to end.
- `eero auth status` shows whether it exists.
- The keyring record is never backed up, because that would write the token to disk.

See [Credentials and config files](/configure/credentials/#legacy-credential-backup).

## Roll back to 2.x

The last release before 3.0.0 is **2.21.8**, on eero-api 6. There's no release based on eero-api 7. In 2.21.8, DNS writes don't apply and `eero network dns show` reads the wrong fields.

```bash
pip install eeroctl==2.21.8
```

The Homebrew tap has no versioned formula, so roll back with pip.

eero-api 6 treats a 3.x credential record as expired and clears it, so restore the session from the backup:

| Mode on 3.x | Steps |
| --- | --- |
| `cookie_file` | `mv ~/.config/eeroctl/cookies.json.pre-v8.bak ~/.config/eeroctl/cookies.json`. The old version continues if the session is still valid on the server. |
| `keyring` | `cookies.json` was deleted when the session moved to the keyring. Restore the backup as above and set `"auth_method": "cookie_file"` in `config.json`, or run `eero auth login` on 2.21.8. |

If you've already deleted the backup, `eero auth login` is the only option.

## Changes in 3.7.0 and 3.8.0

### 3.7.0

- **SQM prompts with Y/N again.** `eero network sqm enable` and `disable` no longer ask for `REBOOT`, print the restart warning, or print the unverified note. They read first and skip an unchanged write, even with `--force`. `eero network sqm show` now reports the real state; its JSON is `{"enabled": true|false}`, or `null` when the network doesn't report it, and the Upload and Download lines are gone. Update scripts that typed `REBOOT` for SQM or parsed the old JSON.
- **`profile schedule set --days`** accepts full day names or three-letter abbreviations in any case. An unknown day is a usage error (exit code 2).
- **Bedtime is changed in place.** If a "Bedtime" entry exists and differs, `eero profile schedule set` changes it instead of creating a duplicate; a disabled Bedtime with matching times is turned back on.
- **New `eero profile schedule update PROFILE SCHEDULE_ID`** with `--name`, `--start`, `--end`, `--days`, and `--enable` or `--disable`. Only the options you pass change; passing none exits with code 2.
- **`eero profile schedule show`** capitalizes day names and shows each entry's ID, which `update` and `delete` take.
- **New `eero profile dns filters show` and `set`** (Eero Plus). `show` uses schema `eero.profile.dns.filters.show/v1`. `set --enable FLAG --disable FLAG` reads first and sends only the flags that differ; naming the same flag in both is a usage error.
- **`eero network list`** includes networks the account administers through Multi-Admin, after the owned ones.
- **"requires Eero Plus" goes to stderr.** Commands that printed it on stdout, which broke JSON output, now leave stdout empty. The exit code is still 11.

### 3.8.0

- **More writes are verified:** `eero profile schedule update` (and `schedule set` when it changes an existing Bedtime), `eero profile create`, `eero profile delete`, and `eero network power-saving schedules create`, `update`, and `delete` no longer print the unverified note. Their prompts are unchanged.
- **`network power-saving schedules create|update --day`** accepts full day names or three-letter abbreviations in any case. An unknown day is a usage error (exit code 2).
- **`eero profile dns filters set` checks its result.** When the network's DNS policies are off, the API accepts the change and applies nothing. The command now says that the API accepted the change but didn't apply it, lists the flags that didn't change, and exits with code 6.

## Changes in 4.0.0

Several commands now exit with an error code where they exited 0, and some output changed.

- **`troubleshoot doctor` exits 1 when a check fails.** The results are still printed. Under `set -e`, a failed check now stops your script, so handle the status, for example with `if ! eero troubleshoot doctor; then …; fi`.
- **`network use` verifies the network before saving it.** If it can't, it exits non-zero and saves nothing, so your previous preferred network stays in place. Sign in before you run it, make sure the machine is online, and check the exit code. An empty ID is a usage error (exit code 2).
- **`auth clear` exits 8 when you decline its prompt.** It also skips the prompt when `EEROCTL_FORCE` or the global `--force`, `-y`, or `--yes` is set. If you rely on the prompt, unset `EEROCTL_FORCE` and don't pass those flags; otherwise, expect the data to be cleared without asking.
- **`auth login` exits 3 after three wrong codes,** and doesn't save the authentication method preference. **`auth logout` exits 1 when the API reports failure.** Check the exit status instead of assuming that either one worked.
- **Empty results in JSON and YAML are an envelope with empty or `null` data,** not a message such as `No devices found`. Check the list in the envelope instead of matching text, for example `jq -e '.data | length == 0'`. For `network forwards list`, check `.data.data`; for `profile apps list`, check `.data.blocked_apps`.
- **Empty results in `list` and `text` output no longer print `No data to display.`** Don't match that message.
- **`network forwards list`, `network dhcp reservations`, `profile apps list`, and `network speedtest show` print an envelope in YAML,** not a table. Parse the envelope.
- **`eero eero updates check` follows `--output`** instead of always printing text. If your script matches the text but sets another format, for example through `EEROCTL_OUTPUT`, read `.data.has_update` from JSON output instead.

## Verified writes

These writes have been verified against a live network and don't print the unverified note:

- `eero device pause`, `unpause`, `unblock`, `rename`, and `type set`
- `eero eero led on`, `off`, and `brightness`, and `eero eero reboot`
- `eero network guest enable`, `disable`, and `set`, and `eero network guest password set` and `clear`
- `eero network sqm enable` and `disable`
- `eero network speedtest run`
- `eero network power-saving schedules create`, `update`, and `delete`
- `eero profile create` and `delete`
- `eero profile schedule set`, `update`, `clear`, and `delete`

Every other write is unverified: eeroctl sends the request the API expects, but nobody has confirmed the effect on a live network. Check the result with the read command that eeroctl names. One read, `eero network members invites`, is also unverified; on some accounts it exits with code 4.

## Related pages

- [Changelog](https://github.com/fulviofreitas/eeroctl/blob/master/CHANGELOG.md)
- [Confirmations and safety](/guides/safety/)
- [Exit codes](/reference/exit-codes/)
