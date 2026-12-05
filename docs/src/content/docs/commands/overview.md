---
title: "Command overview"
description: "Map of every eeroctl command, grouped by noun, with a one-line description, its safety tags, and a link to its full reference entry."
---

eeroctl commands follow a noun-first pattern, `eero <noun> <verb>`, for example
`eero network list` or `eero device block`. Some nouns have nested groups, such as
`eero network dns mode set`. The program installs as both `eero` and `eeroctl`; the two names
run the same program, and this reference uses `eero`.

Options such as `--output`, `--network-id`, `--force`, and `--non-interactive` are
[global options](/configure/global-options/): they always work when you put them right after
`eero` (for example `eero --non-interactive --output json network list`). Many commands also
accept `--output`, `--network-id`, or a force flag after the command name; each command's
reference entry lists the options it accepts there. `--non-interactive`, `--quiet`, `--debug`,
and `--no-color` work only before the command path.
eeroctl is built on [eero-api](https://eero-api-docs.pages.dev/).

## Tags

| Tag | Meaning |
|---|---|
| <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> | The command changes state on the network or account. Commands without this tag only read. |
| <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> | Applying the change restarts every eero on the network. The command prints a warning, even with `--force`, and the outage starts a few minutes after it returns. See [Confirmations and safety](/guides/safety/). |
| <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> | The command asks for confirmation: a yes/no question, or a typed phrase such as `REBOOT` for mesh restarts. Pass `--force` (or the command's own force flag, where its reference entry lists one) to skip it; with `--non-interactive` and no `--force`, the command exits with code `8`. |
| <span class="api-tag api-tag--deprecated" title="Deprecated">deprecated</span> | The command is deprecated and will be removed. No command currently carries this tag. |

## Top level

| Command | Description | Tags |
|---|---|---|
| [`eero --version`](/configure/global-options/) | Print the eeroctl, Python, and eero-api versions, then exit. | |
| [`eero --help`](/configure/global-options/) | Show the global options and the command groups. Every group and command also accepts `--help`. | |

## auth

Sign in, sign out, and inspect the stored session. Reference: [`eero auth`](/commands/auth/).

| Command | Description | Tags |
|---|---|---|
| [`eero auth clear`](/commands/auth/#eero-auth-clear) | Delete the stored session token, any legacy credential backup, and `config.json`. | <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero auth login`](/commands/auth/#eero-auth-login) | Sign in interactively with a verification code sent to your email or phone. |  |
| [`eero auth logout`](/commands/auth/#eero-auth-logout) | End the current session on the Eero API. |  |
| [`eero auth status`](/commands/auth/#eero-auth-status) | Show the stored session state and, by default, confirm it with a live account check. |  |

## account

Account-level settings that aren't tied to one network. Reference: [`eero account`](/commands/account/).

| Command | Description | Tags |
|---|---|---|
| [`eero account consents`](/commands/account/#eero-account-consents) | Opt in to or out of marketing emails. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account email set`](/commands/account/#eero-account-email-set) | Start an email change by sending a verification code to the new address. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account email verify`](/commands/account/#eero-account-email-verify) | Confirm a pending email change with the verification code. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account name set`](/commands/account/#eero-account-name-set) | Set the account holder's name. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account phone set`](/commands/account/#eero-account-phone-set) | Start a phone number change by sending a verification code to the new number. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account phone verify`](/commands/account/#eero-account-phone-verify) | Confirm a pending phone number change with the verification code. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account premium`](/commands/account/#eero-account-premium) | Show the account-wide Eero Plus subscription status. |  |
| [`eero account push set`](/commands/account/#eero-account-push-set) | Change push-notification settings. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## network

Network-wide settings and data. Commands that act on the network itself are on the
[`eero network`](/commands/network/) page; each subgroup has its own page.

### `eero network`

| Command | Description | Tags |
|---|---|---|
| [`eero network channels`](/commands/network/#eero-network-channels) | Show Wi-Fi channel utilization for a time window. |  |
| [`eero network events`](/commands/network/#eero-network-events) | Show recent app events for the network, one page at a time. |  |
| [`eero network list`](/commands/network/#eero-network-list) | List the networks you own and the networks you administer. |  |
| [`eero network ouicheck`](/commands/network/#eero-network-ouicheck) | Run an OUI check for one eero. |  |
| [`eero network permissions`](/commands/network/#eero-network-permissions) | Show your role and per-capability permissions on the network. |  |
| [`eero network premium`](/commands/network/#eero-network-premium) | Show whether Eero Plus is active on the network. |  |
| [`eero network reboot`](/commands/network/#eero-network-reboot) | Restart every eero on the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network rename`](/commands/network/#eero-network-rename) | Rename the network (change its SSID). | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network routing`](/commands/network/#eero-network-routing) | Show the network's routing information. |  |
| [`eero network scan`](/commands/network/#eero-network-scan) | Show the latest channel and neighbor scan. |  |
| [`eero network show`](/commands/network/#eero-network-show) | Show details for the network. |  |
| [`eero network transfer`](/commands/network/#eero-network-transfer) | Show transfer statistics for the network or one device. |  |
| [`eero network use`](/commands/network/#eero-network-use) | Save a network as the preferred network for later commands. |  |

### `eero network backup`

| Command | Description | Tags |
|---|---|---|
| [`eero network backup access-points add`](/commands/network/backup/#eero-network-backup-access-points-add) | Add a backup access point. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points check`](/commands/network/backup/#eero-network-backup-access-points-check) | Start a backup connectivity check. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points delete`](/commands/network/backup/#eero-network-backup-access-points-delete) | Delete a backup access point. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points discover`](/commands/network/backup/#eero-network-backup-access-points-discover) | Show nearby backup SSIDs, or start a discovery scan with `--start`. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points list`](/commands/network/backup/#eero-network-backup-access-points-list) | List the configured backup access points. |  |
| [`eero network backup access-points rearrange`](/commands/network/backup/#eero-network-backup-access-points-rearrange) | Set the order of the backup access points. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup access-points update`](/commands/network/backup/#eero-network-backup-access-points-update) | Change a backup access point's SSID, password, UUID, or enabled state. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup disable`](/commands/network/backup/#eero-network-backup-disable) | Turn off backup internet. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup enable`](/commands/network/backup/#eero-network-backup-enable) | Turn on backup internet. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network backup show`](/commands/network/backup/#eero-network-backup-show) | Show whether backup internet is on. |  |
| [`eero network backup status`](/commands/network/backup/#eero-network-backup-status) | Show cellular backup usage and events. |  |

### `eero network ddns`

| Command | Description | Tags |
|---|---|---|
| [`eero network ddns disable`](/commands/network/ddns/#eero-network-ddns-disable) | Turn off dynamic DNS. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network ddns enable`](/commands/network/ddns/#eero-network-ddns-enable) | Turn on dynamic DNS. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network dhcp`

| Command | Description | Tags |
|---|---|---|
| [`eero network dhcp connection-mode set`](/commands/network/dhcp/#eero-network-dhcp-connection-mode-set) | Set the connection mode to `BRIDGE` or `NAT`. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp leases`](/commands/network/dhcp/#eero-network-dhcp-leases) | List the devices that currently hold an IP address. |  |
| [`eero network dhcp nat-randomization disable`](/commands/network/dhcp/#eero-network-dhcp-nat-randomization-disable) | Turn off NAT port randomization. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp nat-randomization enable`](/commands/network/dhcp/#eero-network-dhcp-nat-randomization-enable) | Turn on NAT port randomization. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation create`](/commands/network/dhcp/#eero-network-dhcp-reservation-create) | Create a DHCP reservation from a JSON object. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation delete`](/commands/network/dhcp/#eero-network-dhcp-reservation-delete) | Delete a DHCP reservation. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservation update`](/commands/network/dhcp/#eero-network-dhcp-reservation-update) | Update a DHCP reservation from a JSON object. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp reservations`](/commands/network/dhcp/#eero-network-dhcp-reservations) | List DHCP reservations. |  |
| [`eero network dhcp set`](/commands/network/dhcp/#eero-network-dhcp-set) | Change the DHCP mode or the custom lease range. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dhcp show`](/commands/network/dhcp/#eero-network-dhcp-show) | Show DHCP, lease, connection, IP, and WAN-type settings. |  |

### `eero network dns`

| Command | Description | Tags |
|---|---|---|
| [`eero network dns caching disable`](/commands/network/dns/#eero-network-dns-caching-disable) | Turn off DNS caching. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns caching enable`](/commands/network/dns/#eero-network-dns-caching-enable) | Turn on DNS caching. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns clear`](/commands/network/dns/#eero-network-dns-clear) | Switch DNS back to automatic (ISP-assigned), keeping stored servers. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns mode set`](/commands/network/dns/#eero-network-dns-mode-set) | Set the DNS mode: automatic, custom servers, or a named provider. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy allow`](/commands/network/dns/#eero-network-dns-policy-allow) | Add a domain to (or remove it from) the network-wide allow list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy allow-cnames`](/commands/network/dns/#eero-network-dns-policy-allow-cnames) | Allow one or more CNAME domains network-wide. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy block`](/commands/network/dns/#eero-network-dns-policy-block) | Add a domain to (or remove it from) the network-wide block list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network dns policy show`](/commands/network/dns/#eero-network-dns-policy-show) | Show the network-wide content-filtering allow and block lists. Eero Plus. |  |
| [`eero network dns providers`](/commands/network/dns/#eero-network-dns-providers) | List the DNS providers this network offers. |  |
| [`eero network dns show`](/commands/network/dns/#eero-network-dns-show) | Show the current DNS mode, servers, and caching state. |  |

### `eero network entitlements`

| Command | Description | Tags |
|---|---|---|
| [`eero network entitlements capabilities`](/commands/network/entitlements/#eero-network-entitlements-capabilities) | Show which features each eero model on the network supports. |  |
| [`eero network entitlements show`](/commands/network/entitlements/#eero-network-entitlements-show) | Show the premium features the network is entitled to. |  |
| [`eero network entitlements upsell`](/commands/network/entitlements/#eero-network-entitlements-upsell) | Show the features available through an upgrade. |  |

### `eero network forwards`

| Command | Description | Tags |
|---|---|---|
| [`eero network forwards create`](/commands/network/forwards/#eero-network-forwards-create) | Create a port forward from a JSON definition. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network forwards delete`](/commands/network/forwards/#eero-network-forwards-delete) | Delete a port forward. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network forwards list`](/commands/network/forwards/#eero-network-forwards-list) | List the port-forwarding rules. |  |
| [`eero network forwards show`](/commands/network/forwards/#eero-network-forwards-show) | Show every field of one port forward. |  |
| [`eero network forwards update`](/commands/network/forwards/#eero-network-forwards-update) | Update a port forward from a JSON object. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network guest`

| Command | Description | Tags |
|---|---|---|
| [`eero network guest disable`](/commands/network/guest/#eero-network-guest-disable) | Turn off the guest network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest enable`](/commands/network/guest/#eero-network-guest-enable) | Turn on the guest network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest password clear`](/commands/network/guest/#eero-network-guest-password-clear) | Remove the guest network's password. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest password set`](/commands/network/guest/#eero-network-guest-password-set) | Set the guest network's password. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest set`](/commands/network/guest/#eero-network-guest-set) | Turn on the guest network and set its name, password, or both. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network guest show`](/commands/network/guest/#eero-network-guest-show) | Show whether the guest network is on, its name, and whether it has a password. |  |

### `eero network members`

| Command | Description | Tags |
|---|---|---|
| [`eero network members cancel-pending-admin`](/commands/network/members/#eero-network-members-cancel-pending-admin) | Cancel your own pending request to become an admin. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite create`](/commands/network/members/#eero-network-members-invite-create) | Create an invite for the owner or admin role. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite delete`](/commands/network/members/#eero-network-members-invite-delete) | Delete a pending invite. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite respond`](/commands/network/members/#eero-network-members-invite-respond) | Accept or decline an invite. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invite update`](/commands/network/members/#eero-network-members-invite-update) | Change an invite's nickname. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members invites`](/commands/network/members/#eero-network-members-invites) | List the network's pending invites. |  |
| [`eero network members list`](/commands/network/members/#eero-network-members-list) | List the people who share access to the network. |  |
| [`eero network members promote`](/commands/network/members/#eero-network-members-promote) | Promote a member to admin. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network members remove-admin`](/commands/network/members/#eero-network-members-remove-admin) | Remove a user's admin role. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network notifications`

| Command | Description | Tags |
|---|---|---|
| [`eero network notifications history`](/commands/network/notifications/#eero-network-notifications-history) | Show the network's notification history, one page at a time. |  |
| [`eero network notifications mark-read`](/commands/network/notifications/#eero-network-notifications-mark-read) | Mark all notifications as read. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network notifications set`](/commands/network/notifications/#eero-network-notifications-set) | Turn individual notification events on or off. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network notifications show`](/commands/network/notifications/#eero-network-notifications-show) | Show which notification events are on. |  |
| [`eero network notifications unread`](/commands/network/notifications/#eero-network-notifications-unread) | Show whether the network has unread notifications. |  |

### `eero network password`

| Command | Description | Tags |
|---|---|---|
| [`eero network password clear`](/commands/network/password/#eero-network-password-clear) | Remove the main Wi-Fi network's password. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network password set`](/commands/network/password/#eero-network-password-set) | Set a new password for the main Wi-Fi network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network power-saving`

| Command | Description | Tags |
|---|---|---|
| [`eero network power-saving disable`](/commands/network/power-saving/#eero-network-power-saving-disable) | Turn off power saving for the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving enable`](/commands/network/power-saving/#eero-network-power-saving-enable) | Turn on power saving for the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules create`](/commands/network/power-saving/#eero-network-power-saving-schedules-create) | Create a power-saving schedule. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules delete`](/commands/network/power-saving/#eero-network-power-saving-schedules-delete) | Delete a power-saving schedule. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network power-saving schedules list`](/commands/network/power-saving/#eero-network-power-saving-schedules-list) | List the network's power-saving schedules. |  |
| [`eero network power-saving schedules update`](/commands/network/power-saving/#eero-network-power-saving-schedules-update) | Change one or more fields of a power-saving schedule. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network security`

| Command | Description | Tags |
|---|---|---|
| [`eero network security band-steering disable`](/commands/network/security/#eero-network-security-band-steering-disable) | Turn off band steering. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security band-steering enable`](/commands/network/security/#eero-network-security-band-steering-enable) | Turn on band steering. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition disable`](/commands/network/security/#eero-network-security-fast-transition-disable) | Turn off 802.11r fast transition. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition enable`](/commands/network/security/#eero-network-security-fast-transition-enable) | Turn on 802.11r fast transition. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security fast-transition show`](/commands/network/security/#eero-network-security-fast-transition-show) | Show the 802.11r fast-transition setting. |  |
| [`eero network security hide-5g disable`](/commands/network/security/#eero-network-security-hide-5g-disable) | Stop hiding the 5 GHz band. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security hide-5g enable`](/commands/network/security/#eero-network-security-hide-5g-enable) | Temporarily hide the 5 GHz band. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security ipv6 disable`](/commands/network/security/#eero-network-security-ipv6-disable) | Turn off upstream IPv6. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security ipv6 enable`](/commands/network/security/#eero-network-security-ipv6-enable) | Turn on upstream IPv6. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security mlo set`](/commands/network/security/#eero-network-security-mlo-set) | Set the network's multi-link operation (MLO) mode. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security passpoint disable`](/commands/network/security/#eero-network-security-passpoint-disable) | Turn off Passpoint. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security passpoint enable`](/commands/network/security/#eero-network-security-passpoint-enable) | Turn on Passpoint. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security proxied-nodes disable`](/commands/network/security/#eero-network-security-proxied-nodes-disable) | Turn off proxied nodes. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security proxied-nodes enable`](/commands/network/security/#eero-network-security-proxied-nodes-enable) | Turn on proxied nodes. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security show`](/commands/network/security/#eero-network-security-show) | Show the network's security and radio settings. |  |
| [`eero network security thread disable`](/commands/network/security/#eero-network-security-thread-disable) | Turn off Thread for the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security thread enable`](/commands/network/security/#eero-network-security-thread-enable) | Turn on Thread for the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security upnp disable`](/commands/network/security/#eero-network-security-upnp-disable) | Turn off UPnP. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security upnp enable`](/commands/network/security/#eero-network-security-upnp-enable) | Turn on UPnP. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security wpa3 disable`](/commands/network/security/#eero-network-security-wpa3-disable) | Turn off WPA3 network-wide. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network security wpa3 enable`](/commands/network/security/#eero-network-security-wpa3-enable) | Turn on WPA3 network-wide. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network speedtest`

| Command | Description | Tags |
|---|---|---|
| [`eero network speedtest history`](/commands/network/speedtest/#eero-network-speedtest-history) | List past speed test results, optionally limited by count or time window. |  |
| [`eero network speedtest run`](/commands/network/speedtest/#eero-network-speedtest-run) | Start a new speed test; results arrive about a minute later. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network speedtest show`](/commands/network/speedtest/#eero-network-speedtest-show) | Show the most recent speed test result. |  |

### `eero network sqm`

| Command | Description | Tags |
|---|---|---|
| [`eero network sqm disable`](/commands/network/sqm/#eero-network-sqm-disable) | Turn off SQM. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network sqm enable`](/commands/network/sqm/#eero-network-sqm-enable) | Turn on SQM. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network sqm show`](/commands/network/sqm/#eero-network-sqm-show) | Show whether SQM is on. |  |

### `eero network subnets`

| Command | Description | Tags |
|---|---|---|
| [`eero network subnets delete`](/commands/network/subnets/#eero-network-subnets-delete) | Delete the configuration of one subnet type. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets filters set`](/commands/network/subnets/#eero-network-subnets-filters-set) | Set subnet content filters from a raw JSON payload. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets filters show`](/commands/network/subnets/#eero-network-subnets-filters-show) | Show the content filters for one subnet. |  |
| [`eero network subnets set`](/commands/network/subnets/#eero-network-subnets-set) | Replace the subnet configuration from a raw JSON payload. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network subnets show`](/commands/network/subnets/#eero-network-subnets-show) | Show the network's subnet configuration. |  |

### `eero network support`

| Command | Description | Tags |
|---|---|---|
| [`eero network support bundle export`](/commands/network/support/#eero-network-support-bundle-export) | Save support and diagnostics data for the network to a local JSON file. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network support show`](/commands/network/support/#eero-network-support-show) | Show the network's support information. |  |

### `eero network thread`

| Command | Description | Tags |
|---|---|---|
| [`eero network thread set`](/commands/network/thread/#eero-network-thread-set) | Turn Thread credential syncing on or off, or regenerate Thread credentials. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network thread show`](/commands/network/thread/#eero-network-thread-show) | Show the network's Thread protocol information. |  |

### `eero network usage`

| Command | Description | Tags |
|---|---|---|
| [`eero network usage breakdown`](/commands/network/usage/#eero-network-usage-breakdown) | Show the network's data usage breakdown over a time window. |  |
| [`eero network usage device`](/commands/network/usage/#eero-network-usage-device) | Show one device's data usage, by MAC address. |  |
| [`eero network usage devices`](/commands/network/usage/#eero-network-usage-devices) | Show data usage per device, optionally for one profile. |  |
| [`eero network usage eero`](/commands/network/usage/#eero-network-usage-eero) | Show data usage through one eero. |  |
| [`eero network usage eeros`](/commands/network/usage/#eero-network-usage-eeros) | Show a data usage summary for each eero. |  |
| [`eero network usage profile`](/commands/network/usage/#eero-network-usage-profile) | Show one profile's data usage. |  |
| [`eero network usage report set`](/commands/network/usage/#eero-network-usage-report-set) | Set the data usage report cadence and notification day. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero network usage report show`](/commands/network/usage/#eero-network-usage-report-show) | Show the data usage report settings. |  |
| [`eero network usage summary`](/commands/network/usage/#eero-network-usage-summary) | Show network-wide data usage over a time window. |  |
| [`eero network usage unprofiled`](/commands/network/usage/#eero-network-usage-unprofiled) | Show data usage for devices that aren't in a profile. |  |

### `eero network wan`

| Command | Description | Tags |
|---|---|---|
| [`eero network wan multistaticip set`](/commands/network/wan/#eero-network-wan-multistaticip-set) | Replace the multi-static-IP configuration from a raw JSON payload. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network wan multistaticip show`](/commands/network/wan/#eero-network-wan-multistaticip-show) | Show the multi-static-IP configuration, or report that it isn't configured. |  |
| [`eero network wan secondary set`](/commands/network/wan/#eero-network-wan-secondary-set) | Replace the secondary WAN configuration from a raw JSON payload. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

### `eero network wpa3`

| Command | Description | Tags |
|---|---|---|
| [`eero network wpa3 set`](/commands/network/wpa3/#eero-network-wpa3-set) | Set the WPA3 mode for the 2.4 GHz band, the 5 GHz band, or both. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero network wpa3 show`](/commands/network/wpa3/#eero-network-wpa3-show) | Show the current WPA3 mode for each band. |  |

## eero

Individual eero nodes: details, restarts, LEDs, nightlight, updates. Reference: [`eero eero`](/commands/eero/).

| Command | Description | Tags |
|---|---|---|
| [`eero eero connections`](/commands/eero/#eero-eero-connections) | Show the connections of one eero node. |  |
| [`eero eero led brightness`](/commands/eero/#eero-eero-led-brightness) | Set a node's LED brightness from 0 to 100 percent. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led cycle`](/commands/eero/#eero-eero-led-cycle) | Cycle a node's LED through a sequence of colors. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led off`](/commands/eero/#eero-eero-led-off) | Turn a node's LED off. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led on`](/commands/eero/#eero-eero-led-on) | Turn a node's LED on. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero led show`](/commands/eero/#eero-eero-led-show) | Show a node's LED state and brightness. |  |
| [`eero eero list`](/commands/eero/#eero-eero-list) | List every eero node in the mesh. |  |
| [`eero eero location set`](/commands/eero/#eero-eero-location-set) | Set a node's location label. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight brightness`](/commands/eero/#eero-eero-nightlight-brightness) | Set an eero Beacon's nightlight brightness from 0 to 100 percent. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight off`](/commands/eero/#eero-eero-nightlight-off) | Turn an eero Beacon's nightlight off. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight on`](/commands/eero/#eero-eero-nightlight-on) | Turn an eero Beacon's nightlight on. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight override`](/commands/eero/#eero-eero-nightlight-override) | Apply a one-time nightlight brightness override on an eero Beacon. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight schedule`](/commands/eero/#eero-eero-nightlight-schedule) | Set or disable an eero Beacon's nightlight schedule. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero eero nightlight show`](/commands/eero/#eero-eero-nightlight-show) | Show an eero Beacon's nightlight settings. |  |
| [`eero eero port`](/commands/eero/#eero-eero-port) | Apply an action, such as disabling data or PoE, to one Ethernet port of a node. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero ports cycle`](/commands/eero/#eero-eero-ports-cycle) | Power-cycle all of a node's Ethernet ports, optionally rebooting the node. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero pppoe set`](/commands/eero/#eero-eero-pppoe-set) | Set the PPPoE username and password a node uses. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero reboot`](/commands/eero/#eero-eero-reboot) | Reboot one eero node. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero show`](/commands/eero/#eero-eero-show) | Show the details of one eero node. |  |
| [`eero eero support`](/commands/eero/#eero-eero-support) | Show a node's support data. |  |
| [`eero eero updates apply`](/commands/eero/#eero-eero-updates-apply) | Install a pending firmware update on every node. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero updates check`](/commands/eero/#eero-eero-updates-check) | Report whether a firmware update is available. |  |
| [`eero eero updates hour set`](/commands/eero/#eero-eero-updates-hour-set) | Set the hour of day the network installs updates. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero eero updates show`](/commands/eero/#eero-eero-updates-show) | Show the network's firmware update status. |  |

## device

Devices (clients) connected to the network. Reference: [`eero device`](/commands/device/).

| Command | Description | Tags |
|---|---|---|
| [`eero device block`](/commands/device/#eero-device-block) | Block a device from the network. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device labels show`](/commands/device/#eero-device-labels-show) | Show the labels the API stores for a device. |  |
| [`eero device list`](/commands/device/#eero-device-list) | List every device known to the network, connected or not. |  |
| [`eero device pause`](/commands/device/#eero-device-pause) | Pause a device's internet access. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device rename`](/commands/device/#eero-device-rename) | Set a device's nickname. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero device show`](/commands/device/#eero-device-show) | Show the details of one device. |  |
| [`eero device type set`](/commands/device/#eero-device-type-set) | Set a device's type. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero device unblock`](/commands/device/#eero-device-unblock) | Unblock a blocked device. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device unpause`](/commands/device/#eero-device-unpause) | Resume a paused device's internet access. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero device wan-access`](/commands/device/#eero-device-wan-access) | Allow or deny a device's access to the secondary WAN. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## profile

Profiles: pausing, schedules, and per-profile filtering. Reference: [`eero profile`](/commands/profile/).

| Command | Description | Tags |
|---|---|---|
| [`eero profile apps block`](/commands/profile/#eero-profile-apps-block) | Add one or more apps to a profile's blocked-app list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile apps list`](/commands/profile/#eero-profile-apps-list) | List the apps blocked for a profile. Eero Plus. |  |
| [`eero profile apps unblock`](/commands/profile/#eero-profile-apps-unblock) | Remove one or more apps from a profile's blocked-app list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile create`](/commands/profile/#eero-profile-create) | Create a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero profile delete`](/commands/profile/#eero-profile-delete) | Delete a profile after you type `DELETE`. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile devices set`](/commands/profile/#eero-profile-devices-set) | Replace the set of devices assigned to a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns allow`](/commands/profile/#eero-profile-dns-allow) | Allow a domain for one profile, or remove it from the profile's allow list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns block`](/commands/profile/#eero-profile-dns-block) | Block a domain for one profile, or remove it from the profile's block list. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns filters set`](/commands/profile/#eero-profile-dns-filters-set) | Turn a profile's content-category filters on or off. Eero Plus. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile dns filters show`](/commands/profile/#eero-profile-dns-filters-show) | Show a profile's content-category filters and whether they can apply. Eero Plus. |  |
| [`eero profile list`](/commands/profile/#eero-profile-list) | List every profile on the network. |  |
| [`eero profile pause`](/commands/profile/#eero-profile-pause) | Pause internet access for every device in a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile rename`](/commands/profile/#eero-profile-rename) | Rename a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule clear`](/commands/profile/#eero-profile-schedule-clear) | Delete every schedule entry of a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule delete`](/commands/profile/#eero-profile-schedule-delete) | Delete one schedule entry of a profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule set`](/commands/profile/#eero-profile-schedule-set) | Create or change a profile's "Bedtime" schedule entry. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile schedule show`](/commands/profile/#eero-profile-schedule-show) | Show a profile's schedule entries and their IDs. |  |
| [`eero profile schedule update`](/commands/profile/#eero-profile-schedule-update) | Change selected fields of one schedule entry. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero profile show`](/commands/profile/#eero-profile-show) | Show the details of one profile. |  |
| [`eero profile unpause`](/commands/profile/#eero-profile-unpause) | Resume internet access for a paused profile. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## activity

Eero Plus activity and history data. Reference: [`eero activity`](/commands/activity/).

| Command | Description | Tags |
|---|---|---|
| [`eero activity categories`](/commands/activity/#eero-activity-categories) | Show blocked-traffic insights for the network over a time window. |  |
| [`eero activity device`](/commands/activity/#eero-activity-device) | Show one device's activity insights. |  |
| [`eero activity devices`](/commands/activity/#eero-activity-devices) | Show activity insights for every device on the network. |  |
| [`eero activity history`](/commands/activity/#eero-activity-history) | Show the network's activity insights of one type over a time window. |  |
| [`eero activity profile`](/commands/activity/#eero-activity-profile) | Show one profile's activity insights, or those of its devices. |  |
| [`eero activity profiles`](/commands/activity/#eero-activity-profiles) | Show activity insights for every profile on the network. |  |

## troubleshoot

Connectivity checks and diagnostics. Reference: [`eero troubleshoot`](/commands/troubleshoot/).

| Command | Description | Tags |
|---|---|---|
| [`eero troubleshoot connectivity`](/commands/troubleshoot/#eero-troubleshoot-connectivity) | Show the network status, public IP address, ISP, and internet health. |  |
| [`eero troubleshoot diagnostics run`](/commands/troubleshoot/#eero-troubleshoot-diagnostics-run) | Start the eero network diagnostics, optionally for one device or symptom. | <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |
| [`eero troubleshoot doctor`](/commands/troubleshoot/#eero-troubleshoot-doctor) | Run a health check of the network, mesh, devices, diagnostics endpoint, and Eero Plus status. |  |
| [`eero troubleshoot ping`](/commands/troubleshoot/#eero-troubleshoot-ping) | Placeholder: show the network diagnostics instead of pinging a host. |  |
| [`eero troubleshoot trace`](/commands/troubleshoot/#eero-troubleshoot-trace) | Placeholder: show the network routing instead of tracing a route. |  |

## completion

Shell completion scripts. Reference: [`eero completion`](/commands/completion/).

| Command | Description | Tags |
|---|---|---|
| [`eero completion bash`](/commands/completion/#eero-completion-bash) | Print a Bash completion script. |  |
| [`eero completion fish`](/commands/completion/#eero-completion-fish) | Print a fish completion script. |  |
| [`eero completion zsh`](/commands/completion/#eero-completion-zsh) | Print a Zsh completion script. |  |
