---
title: Eero nodes
description: List and inspect the eeros in your mesh, restart one eero, control LEDs and the Beacon nightlight, set location labels, manage ports and PPPoE, and check and apply firmware updates with eeroctl.
---

An eero is one node in your mesh: the gateway eero connected to your modem, plus any eeros and Beacons that extend coverage. The [`eero eero`](/commands/eero/) commands read and change individual eeros. (The first `eero` is the program; the second is the command group.)

## List the eeros

```bash
eero eero list
```

[`eero eero list`](/commands/eero/#eero-eero-list) shows every eero on the network with its status, model, and role. To find the gateway and any eero with a pending update:

```bash
eero eero list --output json \
  | jq -r '.data[] | "\(.name)\tgateway=\(.is_gateway)\tupdate=\(.update_available)"'
```

Useful JSON fields include `id`, `serial`, `name`, `location`, `model`, `status`, `is_gateway`, `ip_address`, `os_version`, `update_available`, `connected_clients_count`, `led_on`, and `uptime`.

## Identify an eero

Commands that act on one eero take an `EERO_IDENTIFIER` argument: the eero's ID, its serial number, or its name or location as shown in `eero eero list`.

```bash
eero eero show YOUR-EERO-ID
eero eero show "Living Room"
```

[`eero eero show`](/commands/eero/#eero-eero-show) prints the eero's details. Two related read-only commands:

- [`eero eero connections`](/commands/eero/#eero-eero-connections) shows the eero's connections.
- [`eero eero support`](/commands/eero/#eero-eero-support) shows the eero's support data.

## Restart an eero

[`eero eero reboot`](/commands/eero/#eero-eero-reboot) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> restarts one eero. Devices connected to that eero lose their connection until it comes back; the rest of the mesh keeps working.

```console
$ eero eero reboot "Office"

Proceed with eero reboot (reboots this eero) on Office?
Continue [y/n] (n): y
Reboot initiated for Office
```

To restart every eero at once, use [`eero network reboot`](/guides/networks/#restart-every-eero), which restarts the mesh.

## Control the LEDs

The LED commands are low-risk writes and don't prompt.

```bash
eero eero led show "Kitchen"
eero eero led off "Kitchen"
eero eero led on "Kitchen"
eero eero led brightness "Kitchen" 40
```

`eero eero led brightness` takes a value from 0 to 100. See [`eero eero led`](/commands/eero/#eero-eero-led-show) for `eero eero led cycle`.

## Control the Beacon nightlight

Eero Beacons have a nightlight. The [`eero eero nightlight`](/commands/eero/#eero-eero-nightlight-show) commands work only on Beacons:

```bash
eero eero nightlight show "Hallway"
eero eero nightlight brightness "Hallway" 30
eero eero nightlight schedule "Hallway" --on 20:00 --off 07:00
eero eero nightlight schedule "Hallway" --disable
```

The nightlight commands are low-risk writes and don't prompt. They haven't been verified against a live Beacon, so eeroctl prints a note asking you to check the result with `eero eero nightlight show`.

## Set the location label

[`eero eero location set`](/commands/eero/#eero-eero-location-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> changes the room name shown for an eero:

```console
$ eero eero location set YOUR-EERO-ID "Upstairs Office"
Location set to 'Upstairs Office'
```

## Manage ports

These commands affect devices wired to the eero.

| Task | Command | Risk |
| --- | --- | --- |
| Power-cycle every port | [`eero eero ports cycle YOUR-EERO-ID`](/commands/eero/#eero-eero-ports-cycle) | Medium: confirm. Drops wired devices while the ports reset. |
| Power-cycle every port and restart the eero | `eero eero ports cycle YOUR-EERO-ID --reboot` | Medium: confirm. Restarts that eero. |
| Act on one port | [`eero eero port YOUR-EERO-ID INTERFACE_NUMBER ACTION`](/commands/eero/#eero-eero-port) | Medium: confirm. |

`ACTION` is one of `ENABLE_DATA`, `DISABLE_DATA`, `ENABLE_POE`, `DISABLE_POE`, `ENABLE_PORT`, `DISABLE_PORT`, `RESTART_POWER`, `ENABLE_PORT_SECURITY`, or `DISABLE_PORT_SECURITY`.

## Configure PPPoE

If your ISP requires PPPoE, set the credentials on the gateway eero with [`eero eero pppoe set`](/commands/eero/#eero-eero-pppoe-set) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>:

```bash
eero eero pppoe set YOUR-EERO-ID --username YOUR-PPPOE-USERNAME
```

If you omit `--password`, eeroctl prompts for it with hidden input.

## Firmware updates

Check for and schedule updates with the [`eero eero updates`](/commands/eero/#eero-eero-updates-show) commands:

```bash
eero eero updates show
eero eero updates check
```

Set the hour of the day, from 0 to 23 in the network's time zone, when the network installs updates:

```bash
eero eero updates hour set 3
```

To install a pending update now, run [`eero eero updates apply`](/commands/eero/#eero-eero-updates-apply) <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>:

```bash
eero eero updates apply
```

:::danger[Restarts the mesh]
Applying an update restarts every eero on the network. eeroctl asks you to type `REBOOT`. To avoid an outage during the day, set an update hour instead and let the network update overnight.
:::

## Related pages

- [`eero eero` command reference](/commands/eero/)
- [Diagnostics](/guides/diagnostics/)
- [Confirmations and safety](/guides/safety/)
