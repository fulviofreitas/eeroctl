---
title: Environment variables
description: Set eeroctl's global options with EEROCTL_ environment variables, understand how flags, environment, config.json, and defaults take precedence, and run eeroctl in CI with a session token.
---

Every global option of eeroctl can also be set with an environment variable. Use environment variables to set defaults for one shell session, a container, or a CI job without editing `config.json` or repeating flags on every command.

For a lookup table of every variable, see the [environment variables reference](/reference/environment-variables/).

## How the names are built

eeroctl uses Click's automatic environment variables with the prefix `EEROCTL`. For each [global option](/configure/global-options/), the variable name is `EEROCTL_` followed by the option name in uppercase, with hyphens replaced by underscores:

| Option | Variable |
| --- | --- |
| `--output` | `EEROCTL_OUTPUT` |
| `--network-id` | `EEROCTL_NETWORK_ID` |
| `--non-interactive` | `EEROCTL_NON_INTERACTIVE` |
| `--accept-language` | `EEROCTL_ACCEPT_LANGUAGE` |

Two more variables aren't tied to an option: `EEROCTL_SESSION_TOKEN` supplies a session, and `EEROCTL_CONFIG_DIR` moves the config directory.

## Precedence

When the same setting comes from more than one place, eeroctl uses the first one it finds, in this order:

1. A flag on the command line, such as `--output json`.
2. An environment variable, such as `EEROCTL_OUTPUT=json`.
3. A key in `config.json`, such as `"default_output": "json"`. See [Credentials and config files](/configure/credentials/#configjson).
4. The built-in default, such as `table`.

Not every setting has all four sources. For example, `--force` has no `config.json` key, and `--debug` is off unless a flag or variable turns it on.

## Set a value

String and number options take the value as-is:

```bash
export EEROCTL_OUTPUT=json
export EEROCTL_NETWORK_ID=YOUR-NETWORK-ID
export EEROCTL_GET_RETRIES=2
eero device list          # prints JSON for YOUR-NETWORK-ID
```

On/off options, such as `--quiet` and `--non-interactive`, accept `1`, `true`, `yes`, `on`, `t`, or `y` to turn them on, and `0`, `false`, `no`, `off`, `f`, or `n` to leave them off. Any other value is a usage error (exit code 2).

```bash
export EEROCTL_NON_INTERACTIVE=1
```

An empty value counts as unset.

The values are validated the same way as the flags. For example, `EEROCTL_OUTPUT=xml` fails with exit code 2, because `xml` isn't one of the accepted formats.

## Disable confirmation prompts with EEROCTL_FORCE

`EEROCTL_FORCE=1` has the same effect as passing `--force`: eeroctl skips confirmation prompts, including the typed `REBOOT` prompt for writes that restart the mesh. Because you can forget a variable you set long ago, eeroctl prints a note on stderr each time it takes `--force` from the environment:

```console
$ EEROCTL_FORCE=1 eero network dns caching enable
note: confirmation prompts disabled by EEROCTL_FORCE
...
```

`--quiet` hides the note.

:::danger[Mesh restarts]
With `EEROCTL_FORCE` set, every command that restarts the mesh runs without asking. Don't set it in a shell where you might run a DNS, DHCP, or security command by hand. See [Network settings](/guides/network-settings/#commands-that-restart-the-mesh).
:::

`eero auth clear` is the exception: it only accepts its own `--force` or `-f` flag and ignores `EEROCTL_FORCE`.

## Options on subcommands

Click also derives environment variable names for options that belong to a subcommand, by joining the command path: for example, `EEROCTL_NETWORK_LIST_OUTPUT` for `eero network list --output`. These names are long, untested, and change if a command moves. Use the global variables in the table above instead; a command that declares its own `--output`, `--network-id`, or `--force` inherits the global value when you don't pass the flag to it.

## Example: run eeroctl in CI

This GitHub Actions step runs a read-only health check against your network. It takes the session from a repository secret, never prompts, and fails the job on any non-zero exit code.

```yaml title=".github/workflows/eero-check.yml"
- name: Check the Eero network
  env:
    EEROCTL_SESSION_TOKEN: ${{ secrets.EEROCTL_SESSION_TOKEN }}
    EEROCTL_NETWORK_ID: ${{ vars.EERO_NETWORK_ID }}
    EEROCTL_NON_INTERACTIVE: "1"
    EEROCTL_OUTPUT: json
    EEROCTL_GET_RETRIES: "2"
    EEROCTL_CONFIG_DIR: ${{ runner.temp }}/eeroctl
  run: |
    pip install eeroctl
    eero auth status --check > /dev/null
    eero eero list | jq -r '.data[] | "\(.name)\t\(.status)"'
```

- `EEROCTL_SESSION_TOKEN` keeps the session in memory, so nothing is written to the runner's keyring or disk.
- `EEROCTL_NON_INTERACTIVE` makes any command that needs confirmation fail with exit code 8 instead of hanging.
- `EEROCTL_CONFIG_DIR` keeps the generated `config.json` out of the runner's home directory.

For more on scripting, see [Scripting and automation](/guides/scripting/).

## Related pages

- [Environment variables reference](/reference/environment-variables/)
- [Global options and output](/configure/global-options/)
- [Authentication](/configure/authentication/#use-a-session-token-in-ci)
