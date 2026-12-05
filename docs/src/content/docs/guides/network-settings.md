---
title: Network settings
description: Change DNS, DHCP, guest network, SQM, security, WPA3, and other network-wide settings with eeroctl, and know in advance which commands restart every eero in the mesh.
---

Network settings apply to the whole mesh. Many of them restart every eero when they change, which takes the network offline for a few minutes. Read [Commands that restart the mesh](#commands-that-restart-the-mesh) before you change anything, and especially before you script a change.

eeroctl is built on [eero-api](https://eero-api-docs.pages.dev/). The commands on this page call the same API as the Eero app; many of these writes haven't been verified against a live network, so eeroctl tells you which read command to run to check the result.

## Before you change a setting

1. Read the current value. Every setting group has a `show` command, for example `eero network dns show`.
2. Check whether the command restarts the mesh, in the table below or by the <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> tag in the [command reference](/commands/overview/).
3. Pick a time when a few minutes of downtime is acceptable.
4. Run the command and type the confirmation phrase.
5. Read the value again after the mesh is back up.

Most settings writes are skipped when the setting already has the value you asked for, so running them twice doesn't restart the mesh twice. That includes `eero network dns mode set`, `eero network dns clear`, the security toggles, `eero network wpa3 set`, and power saving. These commands always write, and restart the mesh each time, even when nothing changes:

- `eero network dns caching enable` and `disable`
- `eero network dhcp set`, `connection-mode set`, and `nat-randomization enable` and `disable`
- `eero network wan multistaticip set` and `eero network wan secondary set`
- `eero network subnets set` and `delete`
- `eero device wan-access`
- `eero network reboot` and `eero eero updates apply`

See [Writes that change nothing](/guides/safety/#writes-that-change-nothing).

## Commands that restart the mesh

These commands restart every eero on the network when they apply a change. eeroctl prints this warning first, even when you pass `--force`:

```console
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
```

Then it asks you to type `REBOOT`, unless you pass `--force`. With `--non-interactive` and no `--force`, the command exits with code 8 and changes nothing.

| Area | Commands |
| --- | --- |
| DNS | `eero network dns mode set`, `eero network dns clear`, `eero network dns caching enable`, `eero network dns caching disable` |
| DHCP and routing | `eero network dhcp set`, `eero network dhcp connection-mode set`, `eero network dhcp nat-randomization enable`, `eero network dhcp nat-randomization disable` |
| Security | `eero network security wpa3 enable`, `… wpa3 disable`, `… band-steering enable`, `… band-steering disable`, `… upnp enable`, `… upnp disable`, `… ipv6 enable`, `… ipv6 disable`, `… fast-transition enable`, `… fast-transition disable`, `eero network security mlo set` |
| WPA3 per band | `eero network wpa3 set` |
| Power saving | `eero network power-saving enable`, `eero network power-saving disable` |
| Subnets | `eero network subnets set`, `eero network subnets delete` |
| WAN | `eero network wan multistaticip set`, `eero network wan secondary set`, `eero device wan-access` |
| Whole network | `eero network reboot`, `eero eero updates apply` |

:::danger[The outage starts after the command returns]
The command finishes and prints success before the mesh goes down. If you're connected over Wi-Fi, or through the network you're changing, your session drops a few minutes later. Don't chain several mesh-restarting commands in a script without waiting for the network to come back between them.
:::

Other writes disconnect devices without restarting the mesh:

| Command | Effect | Confirmation |
| --- | --- | --- |
| `eero network password set`, `eero network password clear` | Every device on the main Wi-Fi disconnects and must rejoin. | Type `DISCONNECT` |
| `eero network security hide-5g enable` | Devices on the 5 GHz band disconnect. | Type `DISCONNECT` |
| `eero network security hide-5g disable` | Connected devices might disconnect briefly. | Y/N |
| `eero network rename` | Devices that join by network name might disconnect. | Y/N |
| `eero network guest enable`, `disable`, `set`, `password set`, `password clear` | Guest devices disconnect. | Y/N |
| `eero eero reboot`, `eero eero ports cycle --reboot` | Restarts one eero. | Y/N |

## DNS

Show the current DNS settings, and the providers your network offers:

```bash
eero network dns show
eero network dns providers
```

### Change the DNS mode

[`eero network dns mode set`](/commands/network/dns/#eero-network-dns-mode-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> takes one mode:

| Mode | Effect |
| --- | --- |
| `auto` | Use the DNS servers your ISP assigns. Stored custom servers are kept. |
| `custom` | Use the servers you pass with `--servers`, or re-enable the stored ones. |
| A provider name | Use a provider from `eero network dns providers`. The list comes from your network. |

```console
$ eero network dns mode set custom --servers 192.0.2.53 --servers 2001:db8::53
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
This write has not been verified against a live network by the SDK; check the result with `eero network dns show`.

⚠ Warning: You are about to network dns mode set (reboots every eero on the network) to custom.
This is a high-impact operation that may cause service disruption.

To confirm, type REBOOT and press Enter:
Confirmation: REBOOT
DNS mode set to custom
```

- `--servers` (`-s`) can be repeated and can mix IPv4 and IPv6 addresses, up to two of each.
- `--family ipv4|ipv6|both` restricts the change to one address family. The default is IPv4 for a provider and both families otherwise.
- `--force` (`-f`) skips the prompt, and also rewrites the setting when it already matches, which restarts the mesh anyway.

If DNS already matches what you asked for, eeroctl prints `DNS already configured as requested; no change made.` and doesn't restart the mesh.

### Switch back to automatic DNS

[`eero network dns clear`](/commands/network/dns/#eero-network-dns-clear) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> switches DNS back to the ISP's servers. If DNS is already automatic, it prints `DNS is already automatic; no change made.` and doesn't restart the mesh. It keeps your custom servers stored, so `eero network dns mode set custom` re-enables them later. Pass `--family ipv4` or `--family ipv6` to clear only one family.

### DNS caching and DNS policies

- [`eero network dns caching enable`](/commands/network/dns/#eero-network-dns-caching-enable) and `disable` <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> turn local DNS caching on or off. They always write and restart the mesh, even when caching is already in the state you asked for.
- [`eero network dns policy`](/commands/network/dns/#eero-network-dns-policy-show) commands show and change network-wide domain allow and block lists. They ask for Y/N confirmation and don't restart the mesh.

## DHCP

Read the current DHCP settings, leases, and reservations:

```bash
eero network dhcp show
eero network dhcp leases
eero network dhcp reservations
```

[`eero network dhcp set`](/commands/network/dhcp/#eero-network-dhcp-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> changes the DHCP mode or the lease range:

```bash
eero network dhcp set --mode manual \
  --subnet-ip 192.0.2.0 --subnet-mask 255.255.255.0 \
  --start-ip 192.0.2.100 --end-ip 192.0.2.200
```

Pass at least one of `--mode automatic|manual`, the range options, or `--config-json` for shapes the other options don't cover.

Related commands:

- [`eero network dhcp connection-mode set BRIDGE|NAT`](/commands/network/dhcp/#eero-network-dhcp-connection-mode-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> switches between router (NAT) and bridge mode.
- [`eero network dhcp nat-randomization enable`](/commands/network/dhcp/#eero-network-dhcp-nat-randomization-enable) and `disable` <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> turn NAT port randomization on or off.

`eero network dhcp set`, `connection-mode set`, and `nat-randomization` always write and restart the mesh, even when the setting already matches.
- [`eero network dhcp reservation create`](/commands/network/dhcp/#eero-network-dhcp-reservation-create), `update`, and `delete` manage reserved addresses with `--config-json`. They ask for Y/N confirmation and don't restart the mesh.

## Guest network

```bash
eero network guest show
```

| Task | Command |
| --- | --- |
| Turn the guest network on | [`eero network guest enable`](/commands/network/guest/#eero-network-guest-enable) |
| Turn it off | [`eero network guest disable`](/commands/network/guest/#eero-network-guest-disable) |
| Set its name and password, and turn it on | [`eero network guest set --name "Guest Wi-Fi" --password "YOUR-GUEST-PASSWORD"`](/commands/network/guest/#eero-network-guest-set) |
| Change only the password | [`eero network guest password set`](/commands/network/guest/#eero-network-guest-password-set) |
| Remove the password | [`eero network guest password clear`](/commands/network/guest/#eero-network-guest-password-clear) |

Guest commands ask for Y/N confirmation and disconnect guest devices; they don't restart the mesh. `eero network guest set` always writes and turns the guest network on.

If you omit `--password` from `eero network guest password set`, eeroctl prompts for it with hidden input after you confirm. With `--non-interactive`, `--password` is required, or the command exits with code 2.

:::note
The guest commands have their own `-f`/`--force` but no `--network-id`. To target another network, put the option after `eero`: `eero --network-id YOUR-NETWORK-ID network guest enable`.
:::

## Smart queue management (SQM)

SQM reduces latency when your connection is busy.

```bash
eero network sqm show
eero network sqm enable
eero network sqm disable
```

[`eero network sqm enable`](/commands/network/sqm/#eero-network-sqm-enable) and `disable` ask for Y/N confirmation and don't restart the mesh. If SQM is already in the state you asked for, eeroctl skips the write, even with `--force`.

## Security settings

Show every security setting at once:

```bash
eero network security show
```

| Setting | Commands | Restarts the mesh |
| --- | --- | --- |
| WPA3 | `eero network security wpa3 enable`, `disable` | Yes |
| Band steering | `eero network security band-steering enable`, `disable` | Yes |
| UPnP | `eero network security upnp enable`, `disable` | Yes |
| IPv6 | `eero network security ipv6 enable`, `disable` | Yes |
| 802.11r fast transition | `eero network security fast-transition show`, `enable`, `disable` | Yes |
| Multi-link operation (MLO) | `eero network security mlo set disabled\|single\|multi` | Yes |
| Thread | `eero network security thread enable`, `disable` | No (Y/N) |
| Passpoint | `eero network security passpoint enable`, `disable` | No (Y/N) |
| Proxied nodes | `eero network security proxied-nodes enable`, `disable` | No (Y/N) |
| Hide the 5 GHz band | `eero network security hide-5g enable`, `disable` | No; `enable` disconnects 5 GHz devices |

See [`eero network security`](/commands/network/security/) for each command's options.

## WPA3 per band

[`eero network wpa3 set`](/commands/network/wpa3/#eero-network-wpa3-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> sets the security mode for each band to `WPA2`, `WPA2_WPA3`, or `WPA3`:

```bash
eero network wpa3 show
eero network wpa3 set --band-5 WPA2_WPA3
```

Pass at least one of `--band-2-4` or `--band-5`.

## More settings

| Area | Read | Change | Notes |
| --- | --- | --- | --- |
| [Port forwarding](/commands/network/forwards/) | `eero network forwards list` | `create`, `update`, `delete` with `--config-json` | Y/N confirmation. |
| [Dynamic DNS](/commands/network/ddns/) | `eero network show` | `eero network ddns enable`, `disable` | Y/N confirmation. |
| [Thread](/commands/network/thread/) | `eero network thread show` | `eero network thread set` | Y/N confirmation. |
| [Power saving](/commands/network/power-saving/) | `eero network power-saving schedules list` | `enable`, `disable` restart the mesh; `schedules create`, `update`, `delete` don't | |
| [Subnets](/commands/network/subnets/) | `eero network subnets show` | `set`, `delete` restart the mesh | `subnets filters set` doesn't. |
| [WAN](/commands/network/wan/) | `eero network wan multistaticip show` | `multistaticip set`, `secondary set` restart the mesh | |
| [Backup internet](/commands/network/backup/) (Eero Plus) | `eero network backup show`, `status` | `enable`, `disable`, `access-points …` | Y/N confirmation. |
| [Notifications](/commands/network/notifications/) | `eero network notifications show` | `set`, `mark-read` | Low risk; no prompt. |

Commands that take `--config-json` pass the JSON object to the API unchanged, because the shape isn't documented. Read the current value first and change only what you need.

## Differences from eero-api's guidance

eero-api's own network settings guide marks the security toggles as writes that might restart the mesh. eeroctl treats every command in the [table above](#commands-that-restart-the-mesh) as a definite mesh restart and always asks for `REBOOT`, including `eero network security mlo set`, power saving, subnets, WAN, per-band WPA3, and fast transition. If in doubt, plan for downtime.

## Related pages

- [Confirmations and safety](/guides/safety/)
- [`eero network` command reference](/commands/network/)
- [Recipes](/guides/recipes/)
