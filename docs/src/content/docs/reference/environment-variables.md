---
title: Environment variables
description: Lookup table of every EEROCTL_ environment variable that eeroctl reads, with the option it replaces, accepted values, and default.
---

eeroctl reads the variables below. Each global-option variable has the same effect as passing the option after `eero`. A flag on the command line takes precedence over the variable, and the variable takes precedence over `config.json`. For how to use them, see [Environment variables](/configure/environment-variables/).

An empty value counts as unset.

## Global options

| Variable | Option | Values | Default |
| --- | --- | --- | --- |
| `EEROCTL_DEBUG` | `--debug` | Boolean | Off |
| `EEROCTL_QUIET` | `-q`, `--quiet` | Boolean | Off |
| `EEROCTL_NO_COLOR` | `--no-color` | Boolean | Off |
| `EEROCTL_OUTPUT` | `-o`, `--output` | `table`, `list`, `json`, `yaml`, `text` | `default_output` in `config.json`, else `table` |
| `EEROCTL_NETWORK_ID` | `-n`, `--network-id` | A network ID | `preferred_network_id` in `config.json` |
| `EEROCTL_NON_INTERACTIVE` | `--non-interactive` | Boolean | Off |
| `EEROCTL_FORCE` | `-y`, `--force`, `--yes` | Boolean | Off. When on, eeroctl prints `note: confirmation prompts disabled by EEROCTL_FORCE` on stderr unless `--quiet` is set. |
| `EEROCTL_ACCEPT_LANGUAGE` | `--accept-language` | A language tag, such as `en-US` | `accept_language` in `config.json`, else `en-US` |
| `EEROCTL_GET_RETRIES` | `--get-retries` | An integer, 0 or greater | `get_retries` in `config.json`, else `0` |
| `EEROCTL_NO_LEGACY_COOKIE` | `--no-legacy-cookie` | Boolean | Off (the legacy cookie is sent unless `send_legacy_cookie` is `false` in `config.json`) |

Boolean variables turn the option on with `1`, `true`, `yes`, `on`, `t`, or `y`, and leave it off with `0`, `false`, `no`, `off`, `f`, or `n`, in any case. Any other value, or a value outside an option's allowed choices, is a usage error (exit code 2).

## Session and storage

| Variable | Effect |
| --- | --- |
| `EEROCTL_SESSION_TOKEN` | Supplies the session token directly. eeroctl keeps the session in memory and doesn't read or write the keyring or the cookie file. While it's set, `eero auth login`, `eero auth logout`, and `eero auth clear` exit with code 2. A malformed value exits with code 2. See [Use a session token in CI](/configure/authentication/#use-a-session-token-in-ci). |
| `EEROCTL_CONFIG_DIR` | Directory for `config.json` and `cookies.json`. A leading `~` is expanded. Defaults to `~/.config/eeroctl` on macOS and Linux and `%APPDATA%\eeroctl` on Windows. See [Credentials and config files](/configure/credentials/#config-directory). |

## Not supported

- `NO_COLOR` isn't reliably honored. Use `--no-color` or `EEROCTL_NO_COLOR=1`.
- Click also derives variable names for options declared on subcommands, such as `EEROCTL_NETWORK_LIST_OUTPUT`. They aren't documented or tested; use the global variables above.

## Related pages

- [Environment variables guide](/configure/environment-variables/)
- [Global options and output](/configure/global-options/)
