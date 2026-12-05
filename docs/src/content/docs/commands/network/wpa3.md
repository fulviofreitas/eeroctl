---
title: "eero network wpa3"
description: "Reference for eero network wpa3: show and set the Wi-Fi security mode (WPA2, WPA2/WPA3 mixed, or WPA3) separately for the 2.4 GHz and 5 GHz bands. Setting a mode restarts the mesh."
sidebar:
  label: "wpa3"
---

The `eero network wpa3` commands read and set the Wi-Fi security mode for each radio band
separately. This is different from the whole-network toggle
[`eero network security wpa3 enable|disable`](/commands/network/security/#eero-network-security-wpa3-enable).
For context, see [Network settings](/guides/network-settings/).

:::danger[Restarts the mesh]
`eero network wpa3 set` restarts every eero on the network when the change applies. Before it asks
for confirmation, the command prints the mesh-restart warning, and it prints it even when you pass
`--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

The outage starts a few minutes after the command returns, not immediately. To proceed
interactively, you type the phrase `REBOOT`; with `--non-interactive` you must also pass `--force`.
Older devices that don't support WPA3 can't join a band set to `WPA3`. See
[Network settings](/guides/network-settings/) and [Confirmations and safety](/guides/safety/).
:::

## Commands

| Command | Description |
|---|---|
| [`eero network wpa3 set`](#eero-network-wpa3-set) | Set the WPA3 mode for the 2.4 GHz band, the 5 GHz band, or both. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network wpa3 show`](#eero-network-wpa3-show) | Show the current WPA3 mode for each band. |

## Reference

### `eero network wpa3 set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the security mode for one or both bands. Pass at least one of `--band-2-4` and `--band-5`;
with neither, the command prints `At least one of --band-2-4/--band-5 is required` and exits with
code 2 before any prompt. A band you don't name keeps its current mode.

The command prints the mesh-restart warning and a note that the write isn't verified, asks you to
type `REBOOT` (skipped with `--force`), and then reads the current modes. If every band you named
already has the requested mode, it prints
``Already configured as requested; no change made. Check with `eero network wpa3 show`.``, makes
no write, and exits with code 0. With `--force` (local or global), it writes anyway. Otherwise it
sends the change once and prints ``Write accepted. Verify with `eero network wpa3 show`.``; if the
API doesn't accept the write, it prints `Write was not applied.` and exits with code 1. Messages go
to stderr.

```console title="Synopsis"
eero network wpa3 set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--band-2-4` | `WPA2` \| `WPA2_WPA3` \| `WPA3` | unchanged | New mode for the 2.4 GHz band. |
| `--band-5` | `WPA2` \| `WPA2_WPA3` \| `WPA3` | unchanged | New mode for the 5 GHz band. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the modes already match; `--no-force` turns a global `--force` back off for this command. The mesh-restart warning is still printed. |

Also accepts the [global options](/configure/global-options/) `--network-id`/`-n` after the command name.

```bash
eero network wpa3 set --band-5 WPA2_WPA3
eero network wpa3 set --band-2-4 WPA2 --band-5 WPA3
```

```console
$ eero network wpa3 set --band-5 WPA2_WPA3
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
This write has not been verified against a live network by the SDK; check the result with `eero network wpa3 show`.

⚠ Warning: You are about to network wpa3 set (reboots every eero on the network) network.
This is a high-impact operation that may cause service disruption.

To confirm, type REBOOT and press Enter:
Confirmation: REBOOT
Write accepted. Verify with `eero network wpa3 show`.
```

### `eero network wpa3 show`

Shows the current security mode of each band, as returned by the API. In `table`, `list`, and
`text` output, values under sensitive-looking keys are replaced with `<redacted>`; `json` and
`yaml` output the full payload.

```console title="Synopsis"
eero network wpa3 show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network wpa3 show
eero network wpa3 show --output json
```

## Output formats

`eero network wpa3 show` honors `--output` (`table`, `list`, `json`, `yaml`, `text`) and uses the
`schema` identifier `eero.network.wpa3.show/v1`. `eero network wpa3 set` doesn't take a local
`--output` option and ignores the global one: it prints status messages to stderr. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: `set` with neither band option, an invalid mode, or another Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The network wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, wrong phrase typed, or `--non-interactive` without `--force` | `set` |
| `12` | Per-band WPA3 isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
