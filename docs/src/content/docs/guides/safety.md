---
title: Confirmations and safety
description: How eeroctl classifies writes by risk, which confirmation each tier asks for, how --force, --non-interactive, and EEROCTL_FORCE change that, and how unverified and unchanged writes are reported.
---

Every command that changes state on your network or account goes through the same safety check before it runs. The check decides whether to warn you, whether to ask for confirmation, and what kind of confirmation to ask for. This page explains the rules so you know what to expect, and how to run writes safely from scripts.

## Risk tiers

Each write command has a risk tier. The command reference marks writes with <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>, and the ones that prompt with <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>.

| Tier | Confirmation | Examples |
| --- | --- | --- |
| Low | None. The command runs immediately. | `eero device rename`, `eero eero led off`, `eero profile create`, `eero network speedtest run` |
| Medium | Y or N, default No. | `eero device pause`, `eero eero reboot`, `eero network guest enable`, `eero network sqm enable` |
| High | Type a phrase exactly, in capitals. | Every mesh-restarting write (`REBOOT`), `eero network password set` (`DISCONNECT`), `eero profile delete` (`DELETE`), `eero network members remove-admin` (`REMOVE`) |

Every write that [restarts the mesh](/guides/network-settings/#commands-that-restart-the-mesh) is high risk and asks for `REBOOT`, whatever else is true about it.

`eero auth clear` isn't a network write, but it also asks for Y or N before it deletes your credentials.

## What the prompts look like

Prompts and warnings go to stderr, so they never mix with data on stdout.

A medium-risk write names the command, its consequence, and its target:

```console
$ eero eero reboot "Office"

Proceed with eero reboot (reboots this eero) on Office?
Continue [y/n] (n): y
Reboot initiated for Office
```

A high-risk write asks you to type the phrase:

```console
$ eero network reboot
Warning: Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.
This write has not been verified against a live network by the SDK; check the result with `eero network show`.

⚠ Warning: You are about to network reboot (reboots every eero on the network) network.
This is a high-impact operation that may cause service disruption.

To confirm, type REBOOT and press Enter:
Confirmation: REBOOT
```

If you answer N, eeroctl prints `Error: Operation cancelled by user.` If you type the wrong phrase, it prints `Error: Confirmation phrase mismatch. Expected 'REBOOT'.` Both exit with code 8 and change nothing.

## Warnings that always print

Two messages print on stderr before any prompt, and they print even when you pass `--force` or `--quiet`:

- **The mesh-restart warning**, for every write that restarts the mesh:

  > Applying this change reboots every eero on the network. All clients lose Wi-Fi and internet while the mesh restarts. The outage begins a few minutes after this command returns, not immediately.

- **The pre-prompt unverified note**, which eeroctl prints for writes whose behavior hasn't been verified against a live network:

  > This write has not been verified against a live network by the SDK; check the result with `READ-COMMAND`.

  `READ-COMMAND` is the command that shows the setting, such as `eero network dns show`. Run it after the write to confirm the change took effect.

A second, separate note comes from eero-api. When eero-api flags a write as unverified while the request runs, eeroctl prints one line on stderr per operation:

```console
note: unverified write (OPERATION); verify with `READ-COMMAND`
```

With `--output json` or `yaml`, this SDK note is also added to the envelope's `meta.warnings` list, so scripts can see it. Unlike the pre-prompt note, `--quiet` hides this stderr line, but `meta.warnings` still contains it. `--debug` shows eero-api's original log line instead.

## Skip confirmation with --force

`--force` answers every prompt for you, including the typed phrase. You can pass it in three ways:

- After `eero`, as a global option: `eero --force network reboot`. The short forms are `-y` and `--yes`.
- After the command, if the command declares it: `eero network reboot --force` or `-y`. Some commands use `-f` as the short form instead; check the command's `--help`.
- With the `EEROCTL_FORCE` environment variable. eeroctl prints `note: confirmation prompts disabled by EEROCTL_FORCE` on stderr each time, unless you pass `--quiet`.

A command's own `--no-force` turns off a global `--force` or `EEROCTL_FORCE` for that command.

:::danger
`--force` skips the `REBOOT` prompt. A forced mesh-restarting write takes the whole network offline a few minutes later. Never put `--force` on a mesh-restarting command in an unattended script unless a person has decided that the outage is acceptable.
:::

`eero auth clear` only honors its own `--force` or `-f`; the global option and `EEROCTL_FORCE` don't skip its prompt.

## Never prompt with --non-interactive

`--non-interactive` tells eeroctl that nobody is there to answer. Put it directly after `eero`:

```bash
eero --non-interactive network dns caching enable
```

When a command would prompt, it fails instead:

```console
$ eero --non-interactive device pause YOUR-DEVICE-ID
Error: Operation 'device pause' on 'Kids Tablet' requires confirmation. Use --force to proceed in non-interactive mode.
$ echo $?
8
```

Exit code 8 always means that nothing was changed because confirmation was needed. Low-risk writes still run, because they don't need confirmation.

Combine the two flags when a script has already decided to make the change:

```bash
eero --non-interactive device pause YOUR-DEVICE-ID --force
```

`--non-interactive` also makes commands that would prompt for a secret, such as `eero network password set` and `eero network guest password set`, require `--password`. Without it, they exit with code 2.

:::caution[Put --non-interactive first]
`--non-interactive` is a global option only. `eero device pause YOUR-DEVICE-ID --non-interactive` is a usage error (exit code 2), not a safety failure (exit code 8).
:::

## Writes that change nothing

Most settings writes read the current value first. If it already matches what you asked for, eeroctl skips the write and prints a note on stderr:

```console
Already configured as requested; no change made. Check with `eero network sqm show`.
```

A skipped write exits with code 0 and, for a mesh-restarting setting, doesn't restart the mesh. Two DNS commands use their own messages:

- `eero network dns mode set` prints `DNS already configured as requested; no change made.`
- `eero network dns clear` prints `DNS is already automatic; no change made.`

These commands have no unchanged check. They always send the write, even when the value already matches, and every one of them restarts the mesh:

- [`eero network dns caching enable`](/commands/network/dns/#eero-network-dns-caching-enable) and [`disable`](/commands/network/dns/#eero-network-dns-caching-disable)
- [`eero network dhcp set`](/commands/network/dhcp/#eero-network-dhcp-set)
- [`eero network dhcp connection-mode set`](/commands/network/dhcp/#eero-network-dhcp-connection-mode-set)
- [`eero network dhcp nat-randomization enable`](/commands/network/dhcp/#eero-network-dhcp-nat-randomization-enable) and [`disable`](/commands/network/dhcp/#eero-network-dhcp-nat-randomization-disable)
- [`eero network wan multistaticip set`](/commands/network/wan/#eero-network-wan-multistaticip-set)
- [`eero network wan secondary set`](/commands/network/wan/#eero-network-wan-secondary-set)
- [`eero network subnets set`](/commands/network/subnets/#eero-network-subnets-set) and [`delete`](/commands/network/subnets/#eero-network-subnets-delete)
- [`eero device wan-access`](/commands/device/#eero-device-wan-access)
- [`eero network reboot`](/commands/network/#eero-network-reboot)
- [`eero eero updates apply`](/commands/eero/#eero-eero-updates-apply)

Running one of these twice restarts the mesh twice. Check the current value with the setting's read command before you run one.

When a write is sent, eeroctl reports the API's answer:

| Message | Meaning | Exit code |
| --- | --- | --- |
| ``Write accepted. Verify with `READ-COMMAND`.`` | The API accepted the change. Read it back to confirm it applied. | 0 |
| `Write was not applied.` | The API didn't accept the change. | 1 |

Passing `--force` to most commands also writes when the value already matches. `eero network sqm enable` and `disable` skip an unchanged write even with `--force`. On `dns mode set` and `dns clear`, a forced rewrite still restarts the mesh, and eeroctl warns you that it will.

Depending on the command, the unchanged check runs before or after the confirmation prompt, so you might be asked to confirm a write that turns out to change nothing.

## Related pages

- [Network settings](/guides/network-settings/)
- [Scripting and automation](/guides/scripting/)
- [Exit codes](/reference/exit-codes/)
