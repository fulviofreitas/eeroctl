---
title: "eero network security"
description: "Reference for eero network security: show security and radio settings and toggle WPA3, band steering, UPnP, IPv6, Thread, 802.11r fast transition, MLO mode, Passpoint, proxied nodes, and temporary 5 GHz hiding."
sidebar:
  label: "security"
---

The `eero network security` commands read and toggle the network's security and radio features:
WPA3, band steering, UPnP, upstream IPv6, Thread, 802.11r fast transition, multi-link
operation (MLO), Passpoint, proxied nodes, and temporary hiding of the 5 GHz band. For
task-oriented walkthroughs, see [Network settings](/guides/network-settings/). Related pages:
[`eero network wpa3`](/commands/network/wpa3/) sets the WPA3 mode per band, and
[`eero network thread`](/commands/network/thread/) manages the Thread network's credentials.

Every toggle asks for confirmation before it reads anything, then skips the write when the setting
already has the requested value. Pass `--force` (local `-f` or the global `--force`) to skip the
prompt and to write even when nothing would change. None of the write commands has a local
`--network-id`; to target a network other than your preferred one, put the global option before the
command path, for example `eero --network-id YOUR-NETWORK-ID network security upnp disable`.

:::danger[Restarts the mesh]
The `wpa3`, `band-steering`, `upnp`, `ipv6`, and `fast-transition` `enable`/`disable` commands and
`eero network security mlo set` restart every eero on the network when the change applies. Before it
asks for confirmation, each of these commands prints the mesh-restart warning, and it prints it even
when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
When the setting already has the requested value, no write is sent and the mesh doesn't restart.
See [Network settings](/guides/network-settings/) and
[Confirmations and safety](/guides/safety/).
:::

The `thread`, `passpoint`, and `proxied-nodes` toggles don't restart the mesh and ask a yes/no
question. `hide-5g` disconnects connected clients: `hide-5g enable` asks you to type `DISCONNECT`,
and `hide-5g disable` asks a yes/no question.

## Commands

| Command | Description |
|---|---|
| [`eero network security band-steering disable`](#eero-network-security-band-steering-disable) | Turn off band steering. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security band-steering enable`](#eero-network-security-band-steering-enable) | Turn on band steering. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition disable`](#eero-network-security-fast-transition-disable) | Turn off 802.11r fast transition. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition enable`](#eero-network-security-fast-transition-enable) | Turn on 802.11r fast transition. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition show`](#eero-network-security-fast-transition-show) | Show the 802.11r fast-transition setting. |
| [`eero network security hide-5g disable`](#eero-network-security-hide-5g-disable) | Stop hiding the 5 GHz band. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security hide-5g enable`](#eero-network-security-hide-5g-enable) | Temporarily hide the 5 GHz band. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security ipv6 disable`](#eero-network-security-ipv6-disable) | Turn off upstream IPv6. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security ipv6 enable`](#eero-network-security-ipv6-enable) | Turn on upstream IPv6. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security mlo set`](#eero-network-security-mlo-set) | Set the network's multi-link operation (MLO) mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security passpoint disable`](#eero-network-security-passpoint-disable) | Turn off Passpoint. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security passpoint enable`](#eero-network-security-passpoint-enable) | Turn on Passpoint. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security proxied-nodes disable`](#eero-network-security-proxied-nodes-disable) | Turn off proxied nodes. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security proxied-nodes enable`](#eero-network-security-proxied-nodes-enable) | Turn on proxied nodes. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security show`](#eero-network-security-show) | Show the network's security and radio settings. |
| [`eero network security thread disable`](#eero-network-security-thread-disable) | Turn off Thread for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security thread enable`](#eero-network-security-thread-enable) | Turn on Thread for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security upnp disable`](#eero-network-security-upnp-disable) | Turn off UPnP. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security upnp enable`](#eero-network-security-upnp-enable) | Turn on UPnP. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security wpa3 disable`](#eero-network-security-wpa3-disable) | Turn off WPA3 network-wide. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security wpa3 enable`](#eero-network-security-wpa3-enable) | Turn on WPA3 network-wide. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero network security band-steering disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off band steering for the network. Band steering moves capable clients between the 2.4 GHz and 5 GHz bands.

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security band-steering disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security band-steering disable
eero --network-id YOUR-NETWORK-ID --non-interactive network security band-steering disable --force
```

### `eero network security band-steering enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on band steering for the network. Band steering moves capable clients between the 2.4 GHz and 5 GHz bands.

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security band-steering enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security band-steering enable
```

### `eero network security fast-transition disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off 802.11r fast transition, which helps clients roam between eeros. The command prints the
mesh-restart warning and a note that this write hasn't been verified against a live network, then
asks you to type `REBOOT`.

After you confirm, it reads the current setting (the `enabled` field returned by
[`fast-transition show`](#eero-network-security-fast-transition-show)). If it's already off, it
prints ``Already configured as requested; no change made. Check with `eero network security fast-transition show`.``,
makes no write, and doesn't restart the mesh. Otherwise it writes once and prints `Write accepted.`
with the same check command; if the API doesn't accept the write, it prints `Write was not applied.`
and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security fast-transition disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security fast-transition disable
```

### `eero network security fast-transition enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on 802.11r fast transition, which helps clients roam between eeros. The command prints the
mesh-restart warning and a note that this write hasn't been verified against a live network, then
asks you to type `REBOOT`.

After you confirm, it reads the current setting (the `enabled` field returned by
[`fast-transition show`](#eero-network-security-fast-transition-show)). If it's already on, it
prints ``Already configured as requested; no change made. Check with `eero network security fast-transition show`.``,
makes no write, and doesn't restart the mesh. Otherwise it writes once and prints `Write accepted.`
with the same check command; if the API doesn't accept the write, it prints `Write was not applied.`
and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security fast-transition enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security fast-transition enable
```

### `eero network security fast-transition show`

Shows the network's 802.11r fast-transition setting, as returned by the API. In `table`, `list`,
and `text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and
`yaml` output the full payload.

```console title="Synopsis"
eero network security fast-transition show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network security fast-transition show
eero network security fast-transition show --output json
```

### `eero network security hide-5g disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Stops hiding the network's 5 GHz band. Connected clients disconnect and reconnect while the change applies. Hiding the 5 GHz band is temporary: the API clears the flag on its own after a while. The current state is read from `temporary_flags.hide_5g` on the network record; when the record has no such entry, the band counts as not hidden.

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security hide-5g disable (disconnects connected clients) on network?`. After you confirm, it reads the current state from the network record. If the band is already visible, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security hide-5g disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security hide-5g disable
```

### `eero network security hide-5g enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Temporarily hides the network's 5 GHz band. Connected clients disconnect and reconnect while the change applies. Hiding the 5 GHz band is temporary: the API clears the flag on its own after a while. The current state is read from `temporary_flags.hide_5g` on the network record; when the record has no such entry, the band counts as not hidden.

The command prints a note that this write hasn't been verified against a live network, then asks you to type `DISCONNECT`, because connected clients drop. After you confirm, it reads the current state from the network record. If the band is already hidden, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security hide-5g enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security hide-5g enable
```

### `eero network security ipv6 disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off IPv6 for the network. This is the network's upstream IPv6 setting (`ipv6_upstream` in `eero --output json network security show`).

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security ipv6 disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security ipv6 disable
eero --network-id YOUR-NETWORK-ID --non-interactive network security ipv6 disable --force
```

### `eero network security ipv6 enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on IPv6 for the network. This is the network's upstream IPv6 setting (`ipv6_upstream` in `eero --output json network security show`).

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security ipv6 enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security ipv6 enable
```

### `eero network security mlo set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the network's multi-link operation (MLO) mode. The command prints the mesh-restart warning
and a note that this write hasn't been verified against a live network, then asks you to type
`REBOOT`.

After you confirm, it reads the network's current `mlo_mode`. If it already equals `MODE`, it prints
``Already configured as requested; no change made. Check with `eero network security show`.``, makes
no write, and doesn't restart the mesh. Otherwise it writes once and prints `Write accepted.`; if
the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1. An
invalid `MODE` is a usage error (exit code 2) before any prompt.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security mlo set [OPTIONS] {disabled|single|multi}
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `MODE` | `disabled` \| `single` \| `multi` | Yes | The MLO mode to set. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the mode already matches. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security mlo set multi
eero network security mlo set disabled --force
```

### `eero network security passpoint disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off Passpoint for the network. The current state is read from the network's `passpoint` field.

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security passpoint disable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network record. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security passpoint disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security passpoint disable
```

### `eero network security passpoint enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on Passpoint for the network. The current state is read from the network's `passpoint` field.

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security passpoint enable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network record. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security passpoint enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security passpoint enable
```

### `eero network security proxied-nodes disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off proxied nodes for the network. The current state is read from the network's `proxied_nodes` field.

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security proxied-nodes disable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network record. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security proxied-nodes disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security proxied-nodes disable
```

### `eero network security proxied-nodes enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on proxied nodes for the network. The current state is read from the network's `proxied_nodes` field.

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security proxied-nodes enable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network record. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security proxied-nodes enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security proxied-nodes enable
```

### `eero network security show`

Shows the network's security settings. It reads the security settings and the network record, and
combines them:

- The main table lists WPA3, band steering, UPnP, IPv6, and Thread as `Enabled` or `Disabled`.
- A second table, `Extended Security Settings`, lists `mlo_mode`, `passpoint`, `proxied_nodes`,
  `hide_5g`, and `ddns` from the network record. Values under sensitive-looking keys (for example a
  dynamic DNS token) are replaced with `<redacted>`.

With `--output json`, the command prints the full combined payload. Only passwords, tokens, and secrets are masked
(`********` when set, `null` when unset), so other values can contain identifying data. With
`--output list`, it prints key/value lines, with passwords, tokens, and secrets masked and other sensitive-looking
extended fields redacted. With
`--output yaml` or `--output text`, it currently prints the same tables as the default output.

This command has no local `--output` or `--network-id`; put the global options before the command
path.

```console title="Synopsis"
eero network security show [OPTIONS]
```

```bash
eero network security show
eero --output json network security show | jq '.data.wpa3'
```

### `eero network security thread disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off Thread for the network. This toggles Thread for the network. To read or change the Thread network's credentials, use [`eero network thread`](/commands/network/thread/).

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security thread disable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network's security settings. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security thread disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security thread disable
```

### `eero network security thread enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on Thread for the network. This toggles Thread for the network. To read or change the Thread network's credentials, use [`eero network thread`](/commands/network/thread/).

The command prints a note that this write hasn't been verified against a live network, then asks `Proceed with network security thread enable on network?`. It doesn't restart the mesh. After you confirm, it reads the current state from the network's security settings. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.`` and makes no write. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security thread enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. |

```bash
eero network security thread enable
```

### `eero network security upnp disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off UPnP for the network. UPnP lets devices on the network open ports on the router automatically.

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security upnp disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security upnp disable
eero --network-id YOUR-NETWORK-ID --non-interactive network security upnp disable --force
```

### `eero network security upnp enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on UPnP for the network. UPnP lets devices on the network open ports on the router automatically.

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security upnp enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security upnp enable
```

### `eero network security wpa3 disable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns off WPA3 for the network. This is the network-wide WPA3 toggle. To set the WPA3 mode per band, use [`eero network wpa3 set`](/commands/network/wpa3/#eero-network-wpa3-set).

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already off, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security wpa3 disable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security wpa3 disable
eero --network-id YOUR-NETWORK-ID --non-interactive network security wpa3 disable --force
```

### `eero network security wpa3 enable`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Turns on WPA3 for the network. This is the network-wide WPA3 toggle. To set the WPA3 mode per band, use [`eero network wpa3 set`](/commands/network/wpa3/#eero-network-wpa3-set).

The command prints the mesh-restart warning and a note that this write hasn't been verified against a live network, then asks you to type `REBOOT`. After you confirm, it reads the current state from the network's security settings. If the setting is already on, it prints ``Already configured as requested; no change made. Check with `eero network security show`.``, makes no write, and doesn't restart the mesh. Otherwise it writes once and prints ``Write accepted. Verify with `eero network security show`.``; if the API doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

This command has no local `--network-id`; put the global option before the command path to target a
specific network.

```console title="Synopsis"
eero network security wpa3 enable [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-f` | flag | — | Skip the confirmation prompt, and write even when the setting already has the requested value. The global `--force`/`-y`/`--yes` has the same effect. The mesh-restart warning is still printed. |

```bash
eero network security wpa3 enable
```

## Output formats

`eero network security fast-transition show` honors `--output` (`table`, `list`, `json`, `yaml`,
`text`), locally or globally. `eero network security show` honors only the global `--output`, put
before the command path, and only for `json` and `list`; `yaml` and `text` currently print the
default tables. In `json` and `yaml`, the data is wrapped in the standard envelope with these
`schema` identifiers:

| Command | `schema` |
|---|---|
| `eero network security show` | `eero.network.security.show/v1` (`json` only) |
| `eero network security fast-transition show` | `eero.network.security.fast_transition.show/v1` |

The write commands (every `enable`, `disable`, and `mlo set`) don't take a local `--output` option
and ignore the global one: they print status messages to stderr and nothing to stdout. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: an invalid `MODE` for `mlo set`, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | Every `enable` and `disable`, and `mlo set` |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
