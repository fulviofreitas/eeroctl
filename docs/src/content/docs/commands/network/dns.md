---
title: "eero network dns"
description: "Reference for eero network dns: show DNS settings and the provider catalog, switch between ISP, provider, and custom DNS servers, toggle DNS caching, and manage the network-wide Eero Plus content-filtering allow and block lists."
sidebar:
  label: "dns"
---

The `eero network dns` commands read and change how the network resolves names: the DNS mode
(ISP-assigned, a named provider, or your own servers), DNS caching, and the network-wide
content-filtering allow and block lists that come with Eero Plus. For task-oriented walkthroughs,
see [Network settings](/guides/network-settings/). To filter domains for a single profile instead
of the whole network, use [`eero profile`](/commands/profile/).

:::danger[Restarts the mesh]
`eero network dns mode set`, `eero network dns clear`, and `eero network dns caching enable|disable`
restart every eero on the network when the change applies. Before it asks for confirmation, each of
these commands prints the mesh-restart warning, and it prints it even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

The content-filtering writes (`eero network dns policy allow|block|allow-cnames`) don't restart the
mesh. They ask a yes/no question instead.

## Commands

| Command | Description |
|---|---|
| [`eero network dns caching disable`](#eero-network-dns-caching-disable) | Turn off DNS caching. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns caching enable`](#eero-network-dns-caching-enable) | Turn on DNS caching. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns clear`](#eero-network-dns-clear) | Switch DNS back to automatic (ISP-assigned), keeping stored servers. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns mode set`](#eero-network-dns-mode-set) | Set the DNS mode: automatic, custom servers, or a named provider. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy allow`](#eero-network-dns-policy-allow) | Add a domain to (or remove it from) the network-wide allow list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy allow-cnames`](#eero-network-dns-policy-allow-cnames) | Allow one or more CNAME domains network-wide. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy block`](#eero-network-dns-policy-block) | Add a domain to (or remove it from) the network-wide block list. Eero Plus. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy show`](#eero-network-dns-policy-show) | Show the network-wide content-filtering allow and block lists. Eero Plus. |
| [`eero network dns providers`](#eero-network-dns-providers) | List the DNS providers this network offers. |
| [`eero network dns show`](#eero-network-dns-show) | Show the current DNS mode, servers, and caching state. |

## Reference

### `eero network dns caching disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off DNS caching on the network. The command prints the mesh-restart warning, asks you to
type `REBOOT`, and then sends the change. It doesn't read the current caching state first, so it
writes (and restarts the mesh) even when caching is already off. On success it prints
`DNS caching disabled`; if the API doesn't accept the write, it prints
`Failed to disable DNS caching` and exits with code 1.

This command has no local `--network-id` option. To target a network other than your preferred one,
put the global option before the command path: `eero --network-id YOUR-NETWORK-ID network dns
caching disable`.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dns caching disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. The mesh-restart warning is still printed. |

```bash
eero network dns caching disable
eero --network-id YOUR-NETWORK-ID --non-interactive network dns caching disable --force
```

### `eero network dns caching enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on DNS caching on the network. Like `caching disable`, it doesn't check the current state
first, so every run that you confirm sends a write and restarts the mesh. On success it prints
`DNS caching enabled`; if the API doesn't accept the write, it prints
`Failed to enable DNS caching` and exits with code 1. Use the global `--network-id` before the
command path to target a specific network.

:::caution[Always writes]
This command never skips an unchanged value. Running it again sends the write again and restarts the mesh again, even when nothing changed.
:::

```console title="Synopsis"
eero network dns caching enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt. Same effect as the global `--force`/`-y`/`--yes`; either one is enough. The mesh-restart warning is still printed. |

```bash
eero network dns caching enable
```

### `eero network dns clear`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Switches DNS back to automatic (the servers your ISP assigns) for both address families, or for
one family with `--family`. The change is non-destructive: the network keeps the custom servers
you stored, the same as the eero app's "ISP DNS (Default)" option, so you can turn them back on
later with `eero network dns mode set custom`.

The command reads the current DNS settings first. If the selected families are already automatic,
it prints `DNS is already automatic; no change made.`, makes no write, and exits with code 0.
With `--force` (local `-f` or global `--force`), it rewrites anyway, prints a warning that the
network will restart, and then continues without prompting. On success it prints
`DNS switched to automatic; stored servers retained` (with the family in parentheses when you
passed `--family`).

```console title="Synopsis"
eero network dns clear [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--family` | `ipv4` \| `ipv6` | both families | Switch only this address family to automatic. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when DNS is already automatic. The global `--force`/`-y`/`--yes` has the same effect. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dns clear
eero network dns clear --family ipv6
```

### `eero network dns mode set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the DNS mode. `MODE` is one of:

- `auto` (or `automatic`): use the servers your ISP assigns. Stored custom servers are kept.
- `custom`: use the servers you pass with `--servers`. Without `--servers`, re-enables the custom
  servers the network already stores.
- A provider name, such as one listed by
  [`eero network dns providers`](#eero-network-dns-providers). Names match case-insensitively and
  come from the network itself, so any provider your eeros offer works. If the network serves no
  provider catalog, eeroctl falls back to built-in addresses for `cloudflare`, `google`, and
  `opendns` and prints a warning.

Before anything else, the command validates `--servers`: each value must be an IPv4 or IPv6
address without a zone identifier, with at most two addresses per family. Invalid input exits with
code 2 before any prompt, so you're never asked to approve a mesh restart for a change the API
would reject. An unknown provider name also exits with code 2 and lists the valid names.

The command then reads the current DNS settings. If they already match the request (addresses are
compared as sets, ignoring order and IPv6 notation), it prints
`DNS already configured as requested; no change made.`, makes no write, and exits with code 0.
With `--force` it rewrites anyway after printing a warning. On success it prints, for example,
`DNS mode set to custom`; if the API doesn't accept the write, it exits with code 1.

`--family` limits which address family changes. A provider changes only IPv4 unless you pass
`--family both` or `--family ipv6`. For `custom` with `--servers` and for `auto`, the default is
both families. Passing `--family` with `custom` but no `--servers` is a usage error.

```console title="Synopsis"
eero network dns mode set [OPTIONS] MODE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `MODE` | text | Yes | `auto`, `custom`, or a provider name from `eero network dns providers`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--servers`, `-s` | IP address | — | A custom DNS server. Repeat the option for each server; IPv4 and IPv6 can be mixed, up to 2 per family. Used with `custom`. |
| `--family` | `ipv4` \| `ipv6` \| `both` | `ipv4` for a provider; both families otherwise | Restrict the change to one address family. |
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the settings already match. The global `--force`/`-y`/`--yes` has the same effect. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
# Use a provider from the network's catalogue (IPv4 only)
eero network dns mode set cloudflare

# Apply the provider's IPv4 and IPv6 addresses
eero network dns mode set cloudflare --family both

# Use your own servers
eero network dns mode set custom --servers 192.0.2.53 --servers 2001:db8::53

# Re-enable the custom servers the network already stores
eero network dns mode set custom

# Back to ISP DNS
eero network dns mode set auto
```

An interactive run prints the warnings, then asks for the typed phrase:

```console
$ eero network dns mode set custom --servers 192.0.2.53
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
This write has not been verified against a live network by the SDK; check the result with `eero network dns show`.

⚠ Warning: You are about to network dns mode set (reboots every eero on the network) to custom.
This is a high-impact operation that may cause service disruption.

To confirm, type REBOOT and press Enter:
Confirmation: REBOOT
DNS mode set to custom
```

When eero-api flags the write as not yet characterized, eeroctl also prints one
`note: unverified write (...)` line to stderr naming the check command; in `json` and `yaml` output
of commands that render an envelope, the same note appears in `meta.warnings`.

### `eero network dns policy allow`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Adds a domain to the network-wide content-filtering allow list, or removes it with `--delete`.
Requires Eero Plus; without it, the command exits with code 11. It asks a yes/no question before
writing and doesn't restart the mesh. It doesn't check whether the domain is already on the list.
On success it prints `'example.com' allowed` and suggests checking the result with
`eero network dns policy show`. To allow a domain for specific profiles only, use the
[`eero profile`](/commands/profile/) DNS commands.

```console title="Synopsis"
eero network dns policy allow [OPTIONS] DOMAIN
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DOMAIN` | text | Yes | The domain to allow, for example `example.com`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--delete` | flag | — | Remove the domain from the allow list instead of adding it. |
| `--keep-profiles` | text | — | ID of a profile that this change must leave unaffected. Repeatable. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dns policy allow example.com
eero network dns policy allow example.com --keep-profiles YOUR-PROFILE-ID
eero network dns policy allow example.com --delete --force
```

### `eero network dns policy allow-cnames`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Allows one or more CNAME domains network-wide, in a single write. Requires Eero Plus (exit code 11
otherwise). It asks a yes/no question that names every domain, doesn't restart the mesh, and on
success prints `CNAME domains allowed`.

```console title="Synopsis"
eero network dns policy allow-cnames [OPTIONS] DOMAINS...
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DOMAINS` | text | Yes (one or more) | The CNAME domains to allow, separated by spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dns policy allow-cnames cdn.example.com media.example.net
```

### `eero network dns policy block`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Adds a domain to the network-wide content-filtering block list, or removes it with `--delete`.
Requires Eero Plus (exit code 11 otherwise). It asks a yes/no question before writing, doesn't
restart the mesh, and doesn't check whether the domain is already blocked. On success it prints
`'example.com' blocked` and suggests checking the result with `eero network dns policy show`.

```console title="Synopsis"
eero network dns policy block [OPTIONS] DOMAIN
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `DOMAIN` | text | Yes | The domain to block, for example `example.com`. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--delete` | flag | — | Remove the domain from the block list instead of adding it. |
| `--keep-profiles` | text | — | ID of a profile that this change must leave unaffected. Repeatable. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network dns policy block example.com
eero network dns policy block example.com --delete
```

### `eero network dns policy show`

Shows the network-wide content-filtering policy: the allowed and blocked domain lists. Requires
Eero Plus (exit code 11 otherwise). The response is shown as returned by the API. In `table`,
`list`, and `text` output, values under sensitive-looking keys are replaced with `<redacted>`;
`json` and `yaml` output the full payload.

```console title="Synopsis"
eero network dns policy show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network dns policy show
eero network dns policy show --output json
```

### `eero network dns providers`

Lists the DNS providers the network offers, with each provider's IPv4 and IPv6 addresses. The
names come from the network, not from a list built into eeroctl, and are the values that
[`eero network dns mode set`](#eero-network-dns-mode-set) accepts as `MODE`.

In the default table output, if the network serves no provider catalog, the command prints
`This network served no DNS provider catalogue.` and exits with code 5. With `--output json`,
`yaml`, `text`, or `list`, it prints an empty `providers` list and exits with code 0.

```console title="Synopsis"
eero network dns providers [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network dns providers
eero network dns providers --output json | jq -r '.data.providers[].name'
```

### `eero network dns show`

Shows the current DNS settings: the IPv4 DNS mode, whether DNS caching is on, any custom IPv4
servers, the IPv6 DNS mode, any custom IPv6 servers, and the servers your ISP assigned. IPv6
addresses are shown in compressed form. A field the API didn't return shows as `unknown` rather
than a guessed default.

Structured output contains only the DNS part of the network record (`dns` and
`ipv6.name_servers`), never the Wi-Fi password or other network details.

```console title="Synopsis"
eero network dns show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network dns show
eero network dns show --network-id YOUR-NETWORK-ID --output yaml
```

## Output formats

`eero network dns show`, `eero network dns providers`, and `eero network dns policy show` honor
`--output` (`table`, `list`, `json`, `yaml`, `text`). In `json` and `yaml`, the data is wrapped in
the standard envelope with these `schema` identifiers:

| Command | `schema` |
|---|---|
| `eero network dns show` | `eero.network.dns.show/v2` |
| `eero network dns providers` | `eero.network.dns.providers/v1` |
| `eero network dns policy show` | `eero.network.dns.policy.show/v1` |

The write commands (`caching enable|disable`, `clear`, `mode set`, `policy allow|block|allow-cnames`)
don't take a local `--output` option and ignore the global one: they print status messages to
stderr and nothing to stdout. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" for `mode set` and `clear` (`caching enable` and `caching disable` always write) | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: bad `--servers` address, more than 2 servers per family, unknown provider name, `--family` without servers, or a Click usage error | All; the value checks apply to `mode set` |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found; for `providers`, the network served no provider catalog (table output) | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `caching enable`, `caching disable`, `clear`, `mode set`, `policy allow`, `policy block`, `policy allow-cnames` |
| `11` | Eero Plus required | `policy show`, `policy allow`, `policy block`, `policy allow-cnames` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
