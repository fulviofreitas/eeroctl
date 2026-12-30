---
title: "eero auth"
description: "Reference for eero auth: sign in to your Eero account with an emailed or texted verification code, sign out, clear every stored credential, and check whether the stored session token still works."
sidebar:
  label: "auth"
---

The `eero auth` commands manage the session token that every other command uses to call the eero
API: they log you in, log you out, remove stored credentials, and report the session state. For
the sign-in flow, keyring versus file storage, and scripted use with `EEROCTL_SESSION_TOKEN`, see
[Authentication](/configure/authentication/). For where the token and preferences are stored, see
[Credentials and config files](/configure/credentials/). Account details such as your name, email,
and phone number are managed with [`eero account`](/commands/account/).

:::note[Session token from the environment]
When `EEROCTL_SESSION_TOKEN` is set, the session comes from that variable and nothing is stored on
disk or in the keyring. `eero auth login`, `eero auth logout`, and `eero auth clear` refuse to run,
print `Error: session comes from EEROCTL_SESSION_TOKEN; unset it to manage stored credentials`,
and exit with code 2. `eero auth status` still works and reports the auth method as `env`.
:::

## Commands

| Command | Description |
|---|---|
| [`eero auth clear`](#eero-auth-clear) | Delete the stored session token, any legacy credential backup, and `config.json`. <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero auth login`](#eero-auth-login) | Sign in interactively with a verification code sent to your email or phone. |
| [`eero auth logout`](#eero-auth-logout) | End the current session on the Eero API. |
| [`eero auth status`](#eero-auth-status) | Show the stored session state and, by default, confirm it with a live account check. |

## Reference

### `eero auth clear`

<span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes all locally stored authentication data: the session token (in the keyring and the cookie
file), the plaintext credential backup kept from versions before eero-api 8 if one exists, and
`config.json`, which also removes your saved preferences such as the preferred network and default
output format. You need to run [`eero auth login`](#eero-auth-login) again afterwards. To end the
session on the Eero API as well, run [`eero auth logout`](#eero-auth-logout) first.

Before deleting, it asks `This will clear all authentication data. Continue?` (default: no). If you
answer no, it prints `Error: Cancelled` and exits with code 8. Under `--non-interactive` without
`--force`, it prints `Error: Clearing auth data requires confirmation. Use --force in
non-interactive mode.` and exits with code 8. On success it prints `Authentication data cleared`.

:::note
The command's own `--force`/`-f`, the global `--force`/`-y`/`--yes`, and `EEROCTL_FORCE` all skip
this prompt.
:::

```console title="Synopsis"
eero auth clear [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Required with `--non-interactive`. |

```bash
eero auth clear
eero --non-interactive auth clear --force
```

### `eero auth login`

Signs in to your Eero account interactively. The command prompts for `Email or phone number`, asks
the Eero API to send a verification code there, and then prompts for the code. You get three
attempts; after each wrong code except the last, it offers to resend the code. After the third
wrong code it prints `Too many failed attempts`, exits with code 3, and saves no preferences. After a successful
sign-in it prints `Login successful!` and saves the first network on the account as your preferred
network, so later commands don't need `--network-id`.

If a stored session already works and you didn't pass `--force`, the command prints
`Already authenticated. Use --force to login again.` and exits with code 0. If the stored session
has expired, it prints `Session expired. Starting new login...` and continues. With `--force`, it
discards the stored session and starts a new sign-in.

By default the session token is stored in the system keyring (or wherever your saved preference
says). `--no-keyring` stores it in the cookie file instead, and the choice is saved as your
preference for later commands.

If the API rejects the email or phone number, or can't send the code, the command exits with
code 3. The prompts always appear; `--non-interactive` doesn't apply to this command, so you can't
sign in from a script. For unattended use, set `EEROCTL_SESSION_TOKEN` instead (see
[Authentication](/configure/authentication/)).

:::note
This command's `--force` is its own option, with no short form. It means "sign in again even if
already authenticated". The global `--force`/`-y`/`--yes` doesn't affect it.
:::

```console title="Synopsis"
eero auth login [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force` | flag | — | Start a new sign-in even when the stored session still works. |
| `--no-keyring` | flag | — | Store the session token in the cookie file instead of the system keyring, and remember that choice. |

```bash
eero auth login
eero auth login --force
eero auth login --no-keyring
```

### `eero auth logout`

Ends the current session through the Eero API and removes the stored session token. If no session
is stored, it prints `Not logged in` and exits with code 0.

It prints `Logged out successfully` and exits with code 0 even when the API rejects the request or
can't be reached: eero-api logs the failure and clears the local credentials anyway. In that case
the session might still be valid on Eero's side. If the API rate-limits the request, the command
prints `Error: …`, exits with code 1, and keeps the stored token.

The command also deletes the plaintext credential backup kept from versions before eero-api 8, if
one exists, whether or not a session was active. Your preferences in `config.json` are kept; to
remove those too, use [`eero auth clear`](#eero-auth-clear).

```console title="Synopsis"
eero auth logout [OPTIONS]
```

```bash
eero auth logout
```

### `eero auth status`

Shows the authentication state: the session status, the auth method (`keyring`, `cookie_file`, or
`env` when `EEROCTL_SESSION_TOKEN` is set), the credential schema version, whether the keyring
holds a credential, the cookie file path, and whether a legacy credential backup exists. By
default the command also makes one live API call to read your account, which confirms that the
stored session works and adds account details (account ID, name, Eero Plus status and expiry,
creation date, and the account's users).

The status is one of:

| Status (table) | Status (`list`) | Meaning |
|---|---|---|
| Valid | `valid` | The live account check succeeded. |
| Stored, not verified | `stored_not_verified` | A session is stored, and `--offline` skipped the live check. |
| Invalid | `invalid` | A session is stored, but the live check failed. |
| Not authenticated | `not_authenticated` | No session is stored. |

Without `--check`, the command exits with code 0 whatever the status. With `--check`, it exits
with code 3 when the status is `invalid` or `not_authenticated`, which makes it a sign-in check for
scripts. `--offline` and `--check` can't be combined (exit code 2), because an offline run can't
detect a revoked token and would report success for it. A malformed `EEROCTL_SESSION_TOKEN` also
exits with code 2.

```console title="Synopsis"
eero auth status [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--offline` | flag | — | Report only the locally stored state and skip the live account check (no API call). Can't be combined with `--check`. |
| `--check` | flag | — | Exit with code 3 if not authenticated or the stored session is invalid. Can't be combined with `--offline`. |

```bash
eero auth status
eero auth status --offline
eero auth status --check && echo "logged in"
eero --output json auth status | jq '.data.session_valid'
```

With `--output list`, the command prints one `key value` row per field:

```console
$ eero --output list auth status
status              valid
auth_method         keyring
cookie_file         /home/you/.config/eeroctl/cookies.json
schema_version      2
keyring_available   True
legacy_backup       False
account_id          YOUR-ACCOUNT-ID
account_name        Your Name
premium_status      N/A
premium_expiry      N/A
```

## Output formats

Only `eero auth status` produces data output. It has no local `--output` option, so put the
global option before the command path: `eero --output json auth status`. It honors `json`, `yaml`,
and `text` (structured payload), `list` (the key-value rows shown above), and `table` (the
default). In `json` and `yaml` the payload is wrapped in the standard envelope with `schema`
`eero.auth.status/v2`; it contains `authenticated`, `session_valid` (`true`, `false`, or `null`
after `--offline`), `auth_method`, `storage` (keyring and cookie-file details), and `account`
(`null` when the live check didn't run or failed).

`eero auth login`, `eero auth logout`, and `eero auth clear` ignore `--output` and print only
status messages. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already authenticated" and `Not logged in` | All |
| `1` | Unexpected error, a rate limit while signing out, or the API reported an error while signing in | `login`, `logout`, `status` |
| `2` | Invalid usage: `EEROCTL_SESSION_TOKEN` is set (`login`, `logout`, `clear`), a malformed `EEROCTL_SESSION_TOKEN` or invalid client option (`status`, `logout`, `clear`), `--offline` with `--check`, or a Click usage error | All |
| `3` | Sign-in failed: three wrong verification codes, the code couldn't be requested, or the API rejected the sign-in (`login`); not authenticated or invalid session with `--check` (`status`) | `login`, `status` |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | `clear` |

See [Exit codes](/reference/exit-codes/) for the full list.
