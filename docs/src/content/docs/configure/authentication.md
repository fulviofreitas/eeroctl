---
title: Authentication
description: Sign in to eeroctl with a one-time verification code, reuse and check the stored session, sign out or clear credentials, work around Amazon sign-in, and supply a session token in CI with EEROCTL_SESSION_TOKEN.
---

eeroctl signs in to the Eero cloud the same way the Eero app does: you enter the email address or phone number on your Eero account, Eero sends you a one-time verification code, and you type the code back. There is no password. eeroctl is built on [eero-api](https://eero-api-docs.pages.dev/), which performs the sign-in and stores the resulting session.

## Sign in

Run [`eero auth login`](/commands/auth/#eero-auth-login) and answer the prompts:

```console
$ eero auth login
╭─────────────── Eero Login ───────────────╮
│ Please login to your Eero account.       │
│ A verification code will be sent to you. │
╰──────────────────────────────────────────╯
Email or phone number: you@example.com
Verification code sent!
Verification code (check your email/phone): 123456
Login successful!
```

To sign in with a phone number, enter it in international format, for example `+15555550100`.

After a successful sign-in, eeroctl does the following:

- Stores the session in your system keyring, or in a cookie file if you passed `--no-keyring`. See [Credentials and config files](/configure/credentials/).
- Saves the storage method as `auth_method` in `config.json`.
- Saves the first network on your account as the preferred network, so later commands don't need `--network-id`. Change it with [`eero network use`](/commands/network/#eero-network-use).

If a code is wrong, eeroctl asks `Resend verification code?` and lets you try again. After three failed codes it prints `Too many failed attempts` and exits with code 3; run `eero auth login` again to start over.

### Sign-in options

| Option | Effect |
| --- | --- |
| `--force` | Start a new sign-in even if a working session is stored. |
| `--no-keyring` | Store the session in the cookie file instead of the system keyring. |

## Reuse an existing session

You only sign in once per machine. If a stored session still works, `eero auth login` checks it with a live API call and stops:

```console
$ eero auth login
Already authenticated. Use --force to login again.
```

If the stored session has expired, eeroctl prints `Session expired. Starting new login...`, and asks whether to reuse the stored session before it starts a new sign-in.

## Check the session

[`eero auth status`](/commands/auth/#eero-auth-status) shows where the session is stored and whether it works. By default it makes one live API call to your account to confirm the session.

```bash
eero auth status
```

The table output has a **Session Information** table, and, when the session works, **Account Information** and **Account Users** tables. The **Status** row shows one of these values:

| Status | Meaning |
| --- | --- |
| `Valid` | A session is stored and the live check succeeded. |
| `Stored, not verified` | A session is stored; the live check was skipped with `--offline`. |
| `Invalid` | A session is stored but the API rejected it. Sign in again. |
| `Not authenticated` | No session is stored. |

| Option | Effect |
| --- | --- |
| `--offline` | Report the stored state only, with no API call. |
| `--check` | Exit with code 3 if you are not signed in or the session is invalid. |

`--offline` and `--check` can't be used together, because an offline check can't detect a revoked session. Combining them is a usage error (exit code 2).

Use `--check` in scripts to fail early:

```bash
eero auth status --check > /dev/null || echo "Sign in with: eero auth login"
```

With JSON output, the payload uses schema `eero.auth.status/v2`. `auth status` doesn't declare its own `--output`, so put it after `eero`: `eero --output json auth status`.

```json
{
  "schema": "eero.auth.status/v2",
  "data": {
    "authenticated": true,
    "session_valid": true,
    "auth_method": "keyring",
    "storage": {
      "keyring": { "present": true },
      "cookie_file": {
        "path": "/home/you/.config/eeroctl/cookies.json",
        "present": false,
        "schema_version": null,
        "legacy_backup_present": false
      }
    },
    "account": {
      "id": "YOUR-ACCOUNT-ID",
      "name": "Your Name",
      "premium_status": "active",
      "premium_expiry": null,
      "created_at": "2024-01-01T00:00:00Z",
      "users": [
        {
          "id": "YOUR-USER-ID",
          "name": "Your Name",
          "email": "you@example.com",
          "phone": "+15555550100",
          "role": "owner",
          "created_at": "2024-01-01T00:00:00Z"
        }
      ]
    }
  },
  "meta": { "timestamp": "2026-01-01T12:00:00.123456Z", "network_id": "YOUR-NETWORK-ID", "warnings": [] }
}
```

`session_valid` is `null` with `--offline`. `auth_method` is `keyring`, `cookie_file`, or `env` (when the session comes from `EEROCTL_SESSION_TOKEN`).

## Sign out or clear credentials

eeroctl has two commands that end a session. Choose based on what you want to keep.

| Command | What it does | Prompts |
| --- | --- | --- |
| [`eero auth logout`](/commands/auth/#eero-auth-logout) | Ends the session with the Eero API and clears the session token. Keeps `config.json`, so your preferred network and output settings survive. | No |
| [`eero auth clear`](/commands/auth/#eero-auth-clear) | Removes every stored credential and deletes `config.json`. | Yes, unless you pass `--force` or `-f`, or set `EEROCTL_FORCE` |

Both commands also remove the legacy credential backup if one exists, and print `removed pre-v8 credential backup` on stderr when they do.

```console
$ eero auth clear
This will clear all authentication data. Continue? [y/n] (n): y
Authentication data cleared
```

:::note
`eero auth clear` accepts its own `--force` or `-f`, the global `--force`, `-y`, or `--yes`, and `EEROCTL_FORCE`. If you answer N, or pass `--non-interactive` without any of these, it exits with code 8. In non-interactive mode, it prints `Clearing auth data requires confirmation. Use --force in non-interactive mode.`
:::

## Accounts that sign in with Amazon

Eero accounts that are linked to Amazon and sign in through Amazon might not be able to complete the email or phone-code sign-in that eeroctl uses.

To work around this, give eeroctl a separate standard Eero account with admin access to your network:

1. Create an Eero account with an email address or phone number that is not linked to Amazon.
2. From the Eero app on your main account, invite that account as an admin of your network.
3. Accept the invitation from the second account.
4. Sign in to eeroctl with the second account:

   ```bash
   eero auth login
   ```

5. Confirm that your network is listed:

   ```bash
   eero network list
   ```

`eero network list` includes networks that your account administers through Multi-Admin, after the networks it owns. If the network isn't your preferred network, run `eero network use YOUR-NETWORK-ID`.

Admin accounts can't do everything an owner can. If a command fails with exit code 4 (`Permission denied`), the action needs the owner account; use the Eero app for it.

## Use a session token in CI

For CI jobs and other non-interactive environments, set `EEROCTL_SESSION_TOKEN` to a session token from an existing sign-in. eeroctl then keeps the session in memory only: it doesn't read or write the keyring or the cookie file.

```bash
export EEROCTL_SESSION_TOKEN="YOUR-SESSION-TOKEN"
eero --non-interactive --output json network list
```

While `EEROCTL_SESSION_TOKEN` is set:

- `eero auth login`, `eero auth logout`, and `eero auth clear` refuse to run and exit with code 2: `session comes from EEROCTL_SESSION_TOKEN; unset it to manage stored credentials`. Unset the variable to manage stored credentials.
- `eero auth status` reports `auth_method` as `env`.
- A malformed value, such as one with a line break, fails with exit code 2.
- An empty value counts as unset.

:::caution[Protect the token]
A session token gives full access to your Eero account. Store it in your CI system's secret store, never in a repository, and never print it in logs. eeroctl never logs or echoes the token.
:::

For a complete CI example, see [Environment variables](/configure/environment-variables/#example-run-eeroctl-in-ci).

## Related pages

- [Credentials and config files](/configure/credentials/)
- [`eero auth` command reference](/commands/auth/)
- [Troubleshooting](/troubleshooting/)
