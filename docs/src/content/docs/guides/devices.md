---
title: Devices
description: Find the devices connected to your Eero network, inspect one by ID, MAC address, or name, and rename, pause, block, or change the type of a device with eeroctl.
---

A device is anything that connects to your network: phones, laptops, TVs, and smart-home gear. The [`eero device`](/commands/device/) commands read and change devices on one network. To control many devices at once, for example a child's devices at bedtime, use [profiles](/guides/profiles-and-schedules/) instead.

## List devices

```bash
eero device list
```

[`eero device list`](/commands/device/#eero-device-list) lists every device the network knows about, connected or not. To list only the connected devices with their IP addresses:

```bash
eero device list --output json \
  | jq -r '.data[] | select(.connected) | "\(.display_name)\t\(.ip)\t\(.mac)"'
```

Useful JSON fields include `id`, `mac`, `display_name`, `hostname`, `nickname`, `ip`, `connected`, `wireless`, `connection_type`, `paused`, `blocked`, `profile_name`, and `source_location` (the eero the device is connected to).

If the network has no devices, table output prints `No devices found`, and `json` output has an empty `data` list.

## Identify a device

Commands that act on one device take a `DEVICE_IDENTIFIER` argument. You can pass any of these:

- The device ID, for example `YOUR-DEVICE-ID`.
- The MAC address, for example `00:00:5e:00:53:01`.
- The device's name, as shown in `eero device list`. Quote names that contain spaces.

```bash
eero device show 00:00:5e:00:53:01
eero device show "Living Room TV"
```

[`eero device show`](/commands/device/#eero-device-show) prints the device's details, including its connection, signal, profile, and activity times. If no device matches, the command prints `Device '…' not found` and exits with code 5.

:::tip
Names can change and can be shared by more than one device. In scripts, use the device ID or MAC address.
:::

To see a device's labels, run [`eero device labels show`](/commands/device/#eero-device-labels-show).

## Rename a device

[`eero device rename`](/commands/device/#eero-device-rename) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> sets the device's nickname. It's a low-risk write, so it doesn't prompt.

```console
$ eero device rename 00:00:5e:00:53:01 --name "Office Printer"
Device renamed to 'Office Printer'
```

## Set the device type

[`eero device type set`](/commands/device/#eero-device-type-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> changes the type shown for the device in the Eero app:

```bash
eero device type set YOUR-DEVICE-ID YOUR-DEVICE-TYPE
```

If the device already has that type, eeroctl makes no change and prints `Already configured as requested; no change made.`

## Pause internet access

Pausing stops a device's internet access but keeps it on the local network. It's a medium-risk write, so eeroctl asks you to confirm.

```bash
eero device pause "Kids Tablet"
eero device unpause "Kids Tablet"
```

- [`eero device pause`](/commands/device/#eero-device-pause) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>
- [`eero device unpause`](/commands/device/#eero-device-unpause) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

To pause every device in a profile, optionally for a set time, use [`eero profile pause`](/guides/profiles-and-schedules/#pause-a-profile).

## Block a device

Blocking removes a device from the network entirely; it can't reconnect until you unblock it.

```bash
eero device block 00:00:5e:00:53:01
eero device unblock 00:00:5e:00:53:01
```

- [`eero device block`](/commands/device/#eero-device-block) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>
- [`eero device unblock`](/commands/device/#eero-device-unblock) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

After you block a device, check the result with `eero device list`; the device's `blocked` field is `true`.

## Allow or deny secondary WAN access

On networks with a secondary internet connection, [`eero device wan-access`](/commands/device/#eero-device-wan-access) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> allows or denies a device's use of it. Pass exactly one of `--allow` or `--deny`.

```bash
eero device wan-access YOUR-DEVICE-ID --deny
```

:::danger[Restarts the mesh]
Applying this change restarts every eero on the network, and eeroctl asks you to type `REBOOT`. See [Network settings](/guides/network-settings/#commands-that-restart-the-mesh).
:::

## Skip the prompt in scripts

Pass `--force` (or `-y`) to the command to skip the confirmation, and pass `--non-interactive` after `eero` so any unexpected prompt fails instead of waiting:

```bash
eero --non-interactive device pause YOUR-DEVICE-ID --force
```

See [Confirmations and safety](/guides/safety/) for the full rules.

## Related pages

- [`eero device` command reference](/commands/device/)
- [Profiles and schedules](/guides/profiles-and-schedules/)
- [Usage and activity](/guides/usage-and-activity/): data usage per device
