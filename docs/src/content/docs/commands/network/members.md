---
title: "eero network members"
description: "Reference for eero network members: list the people who share access to a network and its pending invites, create, rename, delete, and answer invites, promote members to admin, and remove or cancel admin roles."
sidebar:
  label: "members"
---

The `eero network members` commands manage who shares access to a network: the current members,
pending invites, and admin roles. Every write asks a yes/no question first, except
`remove-admin`, which asks you to type `REMOVE` because you can't undo it from this command. None of
these commands restarts the mesh. For task-oriented walkthroughs, see [Networks](/guides/networks/);
for how confirmations work, see [Confirmations and safety](/guides/safety/). To see your own
account, use [`eero account`](/commands/account/).

Each write prints a note that it hasn't been verified against a live network and names the command
to check the result with.

## Commands

| Command | Description |
|---|---|
| [`eero network members cancel-pending-admin`](#eero-network-members-cancel-pending-admin) | Cancel your own pending request to become an admin. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite create`](#eero-network-members-invite-create) | Create an invite for the owner or admin role. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite delete`](#eero-network-members-invite-delete) | Delete a pending invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite respond`](#eero-network-members-invite-respond) | Accept or decline an invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite update`](#eero-network-members-invite-update) | Change an invite's nickname. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invites`](#eero-network-members-invites) | List the network's pending invites. |
| [`eero network members list`](#eero-network-members-list) | List the people who share access to the network. |
| [`eero network members promote`](#eero-network-members-promote) | Promote a member to admin. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members remove-admin`](#eero-network-members-remove-admin) | Remove a user's admin role. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network members cancel-pending-admin`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Cancels your own pending request to become an admin of the network. It takes no ID: it always acts
on the signed-in account's request. After a yes/no confirmation, it sends the write and prints
`Pending admin request cancelled.`; if the API doesn't accept the write, it prints
`Failed to cancel pending admin request` and exits with code 1.

This command accepts `--network-id` after the command name but doesn't apply it; to target a
specific network, put the global option before the command path, as in the example. Its local
`--no-force` also doesn't turn off a global `--force`.

```console title="Synopsis"
eero network members cancel-pending-admin [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt. `--no-force` has no effect when the global `--force` is set. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name (currently ignored; see above).

```bash
eero --network-id YOUR-NETWORK-ID network members cancel-pending-admin
```

### `eero network members invite create`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Creates an invite for a role. The invite isn't addressed to anyone: the command takes no email
address or phone number, and the API creates an invite for the role you choose. After a yes/no
confirmation, it prints `Invite created for role 'admin'.` (with your role) and suggests checking
with `eero network members invites`. If the API doesn't accept the write, it prints
`Failed to create invite` and exits with code 1.

```console title="Synopsis"
eero network members invite create [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--role` | `owner` \| `admin` | — | The role the invite grants. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members invite create --role admin
```

### `eero network members invite delete`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Deletes a pending invite. After a yes/no confirmation, it prints
`Invite 'YOUR-INVITE-ID' deleted.`; if the API doesn't accept the write, it exits with code 1. A
nonexistent invite ID exits with code 5 when the API reports it as not found.

```console title="Synopsis"
eero network members invite delete [OPTIONS] INVITE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `INVITE_ID` | text | Yes | The invite's ID, from `eero network members invites`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members invite delete YOUR-INVITE-ID
```

### `eero network members invite respond`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Accepts or declines an invite. Pass `--accept` or `--decline`; with neither, the command prints
`One of --accept/--decline is required` and exits with code 2 before any prompt. If you pass both,
the last one on the command line wins. After a yes/no confirmation, it prints
`Invite 'YOUR-INVITE-ID' accepted.` (or `declined.`); if the API doesn't accept the write, it exits
with code 1.

```console title="Synopsis"
eero network members invite respond [OPTIONS] INVITE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `INVITE_ID` | text | Yes | The ID of the invite to answer. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--accept` | flag | — | Accept the invite. |
| `--decline` | flag | — | Decline the invite. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members invite respond YOUR-INVITE-ID --accept
eero network members invite respond YOUR-INVITE-ID --decline --force
```

### `eero network members invite update`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes an invite's nickname. The nickname is the only field you can change; to grant a different
role, delete the invite and create a new one. After a yes/no confirmation, it prints
`Invite 'YOUR-INVITE-ID' updated.` and suggests checking with `eero network members invites`; if
the API doesn't accept the write, it exits with code 1.

```console title="Synopsis"
eero network members invite update [OPTIONS] INVITE_ID
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `INVITE_ID` | text | Yes | The invite's ID, from `eero network members invites`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--nickname` | text | — | The new nickname for the invite. Required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members invite update YOUR-INVITE-ID --nickname "Living Room tablet"
```

### `eero network members invites`

Lists the network's pending invites, as returned by the API. In `table`, `list`, and `text`
output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml`
output the full payload.

Some accounts can list members but aren't allowed to view invites. In that case the command prints
`Not permitted for this account.` with a short explanation (or, in `json`, `yaml`, and `text`, a
`{"error": "not_permitted", ...}` object) and exits with code 4.

```console title="Synopsis"
eero network members invites [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network members invites
eero network members invites --output json
```

### `eero network members list`

Lists the people who share access to the network. The table shows each member's name, email,
role, and status (email is shown on purpose, because the point of the command is to show who has
access). `list` and `text` output go through the generic renderer, which redacts sensitive-looking
keys, including email; `json` and `yaml` output the full payload. With no members, the table output
prints `No members found`, and `list` and `text` print nothing.

```console title="Synopsis"
eero network members list [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network members list
eero network members list --network-id YOUR-NETWORK-ID --output yaml
```

### `eero network members promote`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Promotes a member to admin. After a yes/no confirmation, it prints
`'YOUR-MEMBER-ID' promoted to admin.` and suggests checking with `eero network members list`; if
the API doesn't accept the write, it exits with code 1.

```console title="Synopsis"
eero network members promote [OPTIONS] MEMBER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `MEMBER` | text | Yes | The member's ID, from `eero network members list --output json`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members promote YOUR-MEMBER-ID
```

### `eero network members remove-admin`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Removes a user's admin role. You can't reverse this from this command alone: giving the role back
takes a new invite or promotion. Because of that, the command asks you to type `REMOVE` instead of
answering yes/no. On success it prints `Admin role removed from 'YOUR-USER-ID'.` and suggests
checking with `eero network members list`; if the API doesn't accept the write, it exits with
code 1.

```console title="Synopsis"
eero network members remove-admin [OPTIONS] USER
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `USER` | text | Yes | The ID of the user whose admin role to remove. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network members remove-admin YOUR-USER-ID
```

An interactive run:

```console
$ eero network members remove-admin YOUR-USER-ID
This write has not been verified against a live network by the SDK; check the result with `eero network members list`.

⚠ Warning: You are about to network members remove-admin YOUR-USER-ID.
This is a high-impact operation that may cause service disruption.

To confirm, type REMOVE and press Enter:
Confirmation: REMOVE
Admin role removed from 'YOUR-USER-ID'.
Verify with `eero network members list`.
```

## Output formats

`eero network members list` and `eero network members invites` honor `--output` (`table`, `list`,
`json`, `yaml`, `text`). In `json` and `yaml`, the data is wrapped in the standard envelope with
these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero network members list` | `eero.network.members.list/v1` |
| `eero network members invites` | `eero.network.members.invites/v1` |

The write commands (`invite create|update|delete|respond`, `promote`, `remove-admin`,
`cancel-pending-admin`) don't take a local `--output` option and ignore the global one: they print
status messages to stderr and nothing to stdout. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `invite respond` without `--accept` or `--decline`, a missing required option, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission; for `invites`, the account isn't permitted to view invites | All |
| `5` | The network, invite, member, or user wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `invite create`, `invite update`, `invite delete`, `invite respond`, `promote`, `remove-admin`, `cancel-pending-admin` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
