---
title: Networks
description: List the networks on your Eero account, choose which one eeroctl acts on, inspect network details, rename the network, change its Wi-Fi password, restart the mesh, and manage the people who can administer it.
---

A network is one Eero mesh: its eeros, its Wi-Fi name and password, and its settings. An Eero account can own several networks and administer others through Multi-Admin. Every `eero network` command acts on one network.

## List your networks

```bash
eero network list
```

[`eero network list`](/commands/network/#eero-network-list) shows each network's ID, name, status, public IP address, and ISP. Networks that your account administers through Multi-Admin appear after the networks it owns.

To get only the IDs, use JSON and `jq`:

```bash
eero network list --output json | jq -r '.data[].id'
```

## Choose the network to act on

eeroctl picks the network for each command in this order:

1. `--network-id` (or `-n`) on the command line.
2. The `EEROCTL_NETWORK_ID` environment variable.
3. `preferred_network_id` in `config.json`.

`eero auth login` sets the preferred network to the first network on your account. To change it, run [`eero network use`](/commands/network/#eero-network-use):

```console
$ eero network use YOUR-NETWORK-ID
Preferred network set to 'Home' (YOUR-NETWORK-ID)
```

To act on another network for one command only:

```bash
eero device list --network-id YOUR-NETWORK-ID
```

## Inspect a network

[`eero network show`](/commands/network/#eero-network-show) prints the network's details, including its settings, DHCP configuration, and the latest speed test result:

```bash
eero network show
```

Related read-only commands:

| Command | Shows |
| --- | --- |
| [`eero network premium`](/commands/network/#eero-network-premium) | Eero Plus subscription status. |
| [`eero network permissions`](/commands/network/#eero-network-permissions) | Your role on the network and what it lets you do. |
| [`eero network entitlements show`](/commands/network/entitlements/#eero-network-entitlements-show) | Eero Plus entitlements for the network. |
| [`eero network routing`](/commands/network/#eero-network-routing) | Routing information. |
| [`eero network transfer`](/commands/network/#eero-network-transfer) | Transfer statistics for the network, or for one device with `--device`. |
| [`eero network scan`](/commands/network/#eero-network-scan) | The latest channel and neighbor scan. |
| [`eero network channels`](/commands/network/#eero-network-channels) | Wi-Fi channel utilization for a time window. |
| [`eero network events`](/commands/network/#eero-network-events) | Recent app events. See [Diagnostics](/guides/diagnostics/#review-recent-events). |

## Rename the network

[`eero network rename`](/commands/network/#eero-network-rename) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> changes the network name, which is also the Wi-Fi name (SSID) that devices see:

```console
$ eero network rename --name "Home Wi-Fi"
This write has not been verified against a live network by the SDK; check the result with `eero network show`.

Proceed with network rename (disconnects connected clients) on to 'Home Wi-Fi'?
Continue [y/n] (n): y
Network renamed to 'Home Wi-Fi'
Note: Network restart may be required
```

Devices that join by network name might disconnect and need to rejoin.

## Change the Wi-Fi password

[`eero network password set`](/commands/network/password/#eero-network-password-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> changes the password of the main Wi-Fi network. Every device disconnects and must rejoin with the new password, so eeroctl asks you to type `DISCONNECT` to confirm.

```bash
eero network password set
```

If you omit `--password`, eeroctl prompts for the new password twice with hidden input, after you confirm, which keeps it out of your shell history. With `--non-interactive`, `--password` is required; without it the command exits with code 2. [`eero network password clear`](/commands/network/password/#eero-network-password-clear) removes the password and also asks for `DISCONNECT`.

To change the guest network password instead, see [Network settings](/guides/network-settings/#guest-network).

## Restart every eero

[`eero network reboot`](/commands/network/#eero-network-reboot) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> restarts the whole mesh:

```bash
eero network reboot
```

:::danger[Network-wide outage]
Every device loses Wi-Fi and internet while the mesh restarts. eeroctl asks you to type `REBOOT` to confirm. To restart a single eero instead, use [`eero eero reboot`](/guides/eeros/#restart-an-eero).
:::

## Manage network members

Owners and admins can see who has access to the network and manage invitations with [`eero network members`](/commands/network/members/):

```bash
eero network members list
eero network members invites
```

| Task | Command |
| --- | --- |
| Create an invite code for an owner or admin | [`eero network members invite create --role admin`](/commands/network/members/#eero-network-members-invite-create) |
| Promote a member to admin | [`eero network members promote`](/commands/network/members/#eero-network-members-promote) |
| Remove a user's admin role | [`eero network members remove-admin`](/commands/network/members/#eero-network-members-remove-admin) |

:::caution[Removing an admin is irreversible]
`eero network members remove-admin` asks you to type `REMOVE`. The user must be invited again to regain access.
:::

`eero network members invites` isn't permitted for every account. When the API refuses it, the command exits with code 4.

## Related pages

- [`eero network` command reference](/commands/network/)
- [Network settings](/guides/network-settings/): DNS, DHCP, guest network, SQM, and security
- [Confirmations and safety](/guides/safety/)
