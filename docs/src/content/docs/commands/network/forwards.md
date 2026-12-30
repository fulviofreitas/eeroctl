---
title: "eero network forwards"
description: "Reference for eero network forwards: list and show the network's port-forwarding rules, and create, update, or delete a rule from a JSON definition."
sidebar:
  label: "forwards"
---

The `eero network forwards` commands manage port forwarding: rules that send traffic arriving on an
external port to a device on your network. You can list and inspect the rules, and create, update,
or delete them. A port forward usually points at a device with a fixed address, which you set up
with a [DHCP reservation](/commands/network/dhcp/#eero-network-dhcp-reservation-create). For
task-oriented walkthroughs, see [Network settings](/guides/network-settings/).

The writes ask a yes/no question before they run and don't restart the mesh. See
[Confirmations and safety](/guides/safety/).

## Commands

| Command | Description |
|---|---|
| [`eero network forwards create`](#eero-network-forwards-create) | Create a port forward from a JSON definition. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network forwards delete`](#eero-network-forwards-delete) | Delete a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network forwards list`](#eero-network-forwards-list) | List the port-forwarding rules.  |
| [`eero network forwards show`](#eero-network-forwards-show) | Show every field of one port forward.  |
| [`eero network forwards update`](#eero-network-forwards-update) | Update a port forward from a JSON object. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network forwards create`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Creates a port forward. The rule's fields aren't documented by the Eero API, so you pass the object
the API expects, as JSON, with `--config-json`; eeroctl sends it unchanged. To see the field names
the API uses, run `eero --output json network forwards list` on a network that already has a rule.
The value must be a non-empty JSON object; anything else exits with code 2 before any prompt. The
command then asks a yes/no question and sends the rule. On success it prints
`Port forward created.` and suggests checking the result with `eero network forwards list`.

```console title="Synopsis"
eero network forwards create [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | The forward definition. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network forwards create --config-json \
  '{"name": "Web server", "external_port": 8080, "internal_ip": "192.0.2.10", "internal_port": 80, "protocol": "tcp"}'
```

This example uses the field names that `eero network forwards list` reads for its table columns.
eeroctl doesn't check them; if the API expects different names, use the ones your network's
existing rules show.

### `eero network forwards delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes a port forward. The command asks a yes/no question that names the forward ID, then sends
the delete. On success it prints `Port forward deleted.`

```console title="Synopsis"
eero network forwards delete [OPTIONS] FORWARD_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `FORWARD_ID` | text | Yes | The forward's ID, as shown by `eero network forwards list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network forwards delete YOUR-FORWARD-ID
eero --non-interactive network forwards delete YOUR-FORWARD-ID --force
```

### `eero network forwards list`

Lists the port-forwarding rules. The default output is a `Port Forwards` table with the columns ID,
Name, External Port, Internal IP, Internal Port, and Protocol; if there are none, it prints
`No port forwards configured` and exits with code 0. `--output json` and `yaml` print the API
response in the standard envelope (the rules are under `.data.data`, inside the API's own response
object). With no rules, `text` also prints that response instead of the message. Otherwise, every
other format prints the table.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network forwards list [OPTIONS]
```

```bash
eero network forwards list
eero --output json network forwards list
```

### `eero network forwards show`

Shows every field of one port forward. The command reads the full list of rules and picks the one
whose ID matches `FORWARD_ID` exactly. If none matches, it prints
`Port forward 'FORWARD_ID' not found` and exits with code 5. This includes an ID that isn't valid
at all, which is reported as not found rather than as a usage error.

The default output is a panel titled `Port Forward: FORWARD_ID` with one `key: value` line per
field. `--output json` prints the rule in the standard envelope, and `--output list` prints
`key: value` lines; `yaml` and `text` print the same panel as `table`.

This command has no local options. To choose the network or output format, put the global options
before the command path.

```console title="Synopsis"
eero network forwards show [OPTIONS] FORWARD_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `FORWARD_ID` | text | Yes | The forward's ID, as shown by `eero network forwards list`. |

```bash
eero network forwards show YOUR-FORWARD-ID
eero --output json network forwards show YOUR-FORWARD-ID
```

### `eero network forwards update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Updates a port forward with the fields you pass as a JSON object in `--config-json`. The value must
be a non-empty JSON object; anything else exits with code 2 before any prompt. The command asks a
yes/no question that names the forward ID, then sends the change. On success it prints
`Port forward updated.` and suggests checking the result with `eero network forwards list`.

```console title="Synopsis"
eero network forwards update [OPTIONS] FORWARD_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `FORWARD_ID` | text | Yes | The forward's ID, as shown by `eero network forwards list`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--config-json` | JSON object | — | The fields to change. At least one field. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network forwards update YOUR-FORWARD-ID --config-json '{"internal_ip": "192.0.2.20"}'
```

## Output formats

`eero network forwards list` honors only `json`, and `eero network forwards show` honors `json` and
`list`; both take the global `--output` before the command path, and other formats print the table
or panel.

| Command | `schema` |
|---|---|
| `eero network forwards list` | `eero.network.forwards.list/v1` |
| `eero network forwards show` | `eero.network.forwards.show/v1` |

The write commands (`create`, `update`, `delete`) print status messages to stderr and ignore
`--output`. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including an empty rule list | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: invalid or empty `--config-json`, a missing argument, or a Click usage error | All; the JSON checks apply to `create` and `update` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found; for `show`, no rule has that ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined or `--non-interactive` without `--force` | `create`, `update`, `delete` |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
