---
title: Credentials and config files
description: Where eeroctl stores your session (system keyring or cookie file), where the config directory lives on each operating system, every config.json key with its default, file permissions, and the legacy credential backup.
---

eeroctl keeps two kinds of state on disk: your **session**, which proves to the Eero API that you signed in, and your **preferences**, such as the preferred network and default output format. Both live in the eeroctl config directory, except when the session is stored in your system keyring.

## Where the session is stored

The `auth_method` key in `config.json` decides where eeroctl keeps the session. [`eero auth login`](/commands/auth/#eero-auth-login) sets it when you sign in.

| `auth_method` | Storage | How you get it |
| --- | --- | --- |
| `keyring` (default) | The operating system's keyring: macOS Keychain, Windows Credential Manager, or a Secret Service provider such as GNOME Keyring on Linux. The record uses service `eero-api` and account `auth-tokens`. | `eero auth login` |
| `cookie_file` | `cookies.json` in the config directory, as plain JSON. | `eero auth login --no-keyring` |

Use `cookie_file` on machines without a working keyring, such as headless servers and containers. Because the file holds a bearer token, keep the config directory private (eeroctl sets its permissions for you; see [File permissions](#file-permissions)).

:::note[Switching back to the keyring]
After you sign in with `--no-keyring`, later `eero auth login` runs keep using the cookie file. To switch back, set `"auth_method": "keyring"` in `config.json`, and then run `eero auth login --force`.
:::

To see which method is active and whether a credential is present in each store, run [`eero auth status`](/commands/auth/#eero-auth-status). Its `Keyring Available` row reports whether the keyring currently holds an eeroctl credential.

When `EEROCTL_SESSION_TOKEN` is set, eeroctl ignores both stores and keeps the session in memory. See [Use a session token in CI](/configure/authentication/#use-a-session-token-in-ci).

## Config directory

| Platform | Default location |
| --- | --- |
| macOS and Linux | `~/.config/eeroctl/` |
| Windows | `%APPDATA%\eeroctl\` |

To use a different directory, set `EEROCTL_CONFIG_DIR`. A leading `~` is expanded. An empty value is ignored.

```bash
export EEROCTL_CONFIG_DIR=~/eeroctl-work
eero auth login
```

Separate config directories let you keep independent sessions, for example one per Eero account. eeroctl creates the directory on first use.

The directory contains these files:

| File | Contents |
| --- | --- |
| `config.json` | Preferences. Created with defaults on every run if it's missing. |
| `cookies.json` | The session, when `auth_method` is `cookie_file`. Written by eero-api. |
| `cookies.json.pre-v8.bak` | A one-time backup of a credential file from eeroctl 2.x. See [Legacy credential backup](#legacy-credential-backup). |

## config.json

eeroctl reads `config.json` on every command. If a key is missing, eeroctl adds it with its default value.

```json title="~/.config/eeroctl/config.json"
{
  "default_output": "table",
  "auth_method": "keyring",
  "preferred_network_id": null,
  "accept_language": "en-US",
  "get_retries": 0,
  "send_legacy_cookie": true
}
```

| Key | Default | Description | Overridden by |
| --- | --- | --- | --- |
| `default_output` | `"table"` | Output format when you don't pass `--output`: `table`, `list`, `json`, `yaml`, or `text`. | `--output`, `EEROCTL_OUTPUT` |
| `auth_method` | `"keyring"` | Session storage: `keyring` or `cookie_file`. | `eero auth login --no-keyring` (and saves `cookie_file`) |
| `preferred_network_id` | `null` | Network that commands act on when you don't pass `--network-id`. Set by `eero auth login` and `eero network use`. | `--network-id`, `EEROCTL_NETWORK_ID` |
| `accept_language` | `"en-US"` | `Accept-Language` header sent to the Eero API. | `--accept-language`, `EEROCTL_ACCEPT_LANGUAGE` |
| `get_retries` | `0` | Extra retry attempts for read (GET) requests after a transport error or a 5xx response. Writes are never retried. | `--get-retries`, `EEROCTL_GET_RETRIES` |
| `send_legacy_cookie` | `true` | Whether to send the legacy `s=` session cookie alongside the token header. | `--no-legacy-cookie`, `EEROCTL_NO_LEGACY_COOKIE` (turn it off only) |

Flags and environment variables take precedence over `config.json`. See [Environment variables](/configure/environment-variables/) for the full order.

:::caution[Keep the file valid JSON]
If `config.json` can't be parsed, eeroctl replaces it with a fresh file of default values the next time it runs. Your preferred network is lost, and so is an `auth_method` of `cookie_file`. Validate the file after you edit it by hand, for example with `python3 -m json.tool config.json`.
:::

`eero auth clear` deletes `config.json`; `eero auth logout` keeps it.

## File permissions

On every run, eeroctl sets the config directory's permissions to `0700` (owner only), so other users on the machine can't read the session in `cookies.json`. If it can't change the permissions, for example on a file system that doesn't support them, it continues without an error.

eeroctl doesn't change the permissions of `config.json`; it gets your default file permissions. The directory's `0700` mode protects it.

## Legacy credential backup

eeroctl 3.0.0 moved to eero-api 8, which stores credentials in a newer format. The first time eeroctl 3.x finds a credential file in the old (eeroctl 2.x) format, it copies it to `cookies.json.pre-v8.bak` before eero-api converts it. The backup lets you roll back to eeroctl 2.x without signing in again.

- The backup is created once, with permissions `0600`, and never overwritten.
- It's created only for an old-format file. Files already in the new format are never backed up.
- It's not created when `EEROCTL_SESSION_TOKEN` is set.
- `eero auth logout` and `eero auth clear` delete it.
- `eero auth status` shows whether it exists (`Legacy Backup` row, or `storage.cookie_file.legacy_backup_present` in JSON).

The backup holds a plaintext session token. Once you no longer need a rollback, delete the file, or run `eero auth logout` (which also ends your session). For rollback steps, see the [migration guide](/project/migration/).

## Related pages

- [Authentication](/configure/authentication/)
- [Environment variables](/configure/environment-variables/)
- [Global options and output](/configure/global-options/)
