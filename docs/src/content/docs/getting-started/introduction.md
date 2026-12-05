---
title: Introduction
description: What eeroctl is, who it is for, how it relates to the eero-api SDK, and the command and safety models every eeroctl command follows.
---

eeroctl is an unofficial command-line interface for Eero mesh Wi-Fi networks. You use it to sign in to your Eero account, read the state of your networks, eeros, devices, and profiles, and change settings from a terminal or a script.

eeroctl is built on [eero-api](https://eero-api-docs.pages.dev/), an asynchronous Python SDK for the Eero cloud API. eero-api handles sign-in, session storage, and the HTTP calls; eeroctl turns those calls into commands with readable tables, machine-readable JSON and YAML, confirmation prompts, and fixed exit codes. If you want to write your own Python program instead of calling a CLI, use eero-api directly.

## Who eeroctl is for

- **Network owners** who want to check status, restart an eero, pause a device, or change DNS without opening the mobile app.
- **Home-lab and automation users** who want to run speed tests on a schedule, export device lists, or feed network state into other tools.
- **AI agents and scripts** that need structured output and predictable failures. See [Use with AI agents](/project/ai-agents/).

## The command model

Every command follows the pattern `eero <noun> <verb>`. The program is installed under two names, `eero` and `eeroctl`; they are the same program.

```bash
eero network list
eero device show YOUR-DEVICE-ID
eero eero reboot YOUR-EERO-ID
eero network dns mode set auto
```

The top-level nouns are:

| Noun | What it manages |
| --- | --- |
| [`auth`](/commands/auth/) | Signing in, signing out, and session status. |
| [`account`](/commands/account/) | Your Eero account: name, email, phone, Eero Plus status. |
| [`network`](/commands/network/) | Network-wide settings: DNS, DHCP, guest network, security, SQM, usage, and more. |
| [`eero`](/commands/eero/) | Individual eeros (mesh nodes): status, reboot, LEDs, updates. |
| [`device`](/commands/device/) | Devices connected to the network: block, pause, rename. |
| [`profile`](/commands/profile/) | Profiles and parental controls: pause, schedules, content filters. |
| [`activity`](/commands/activity/) | Activity insights (Eero Plus). |
| [`troubleshoot`](/commands/troubleshoot/) | Connectivity checks and diagnostics. |
| [`completion`](/commands/completion/) | Shell completion scripts. |

Most commands act on one network. eeroctl uses the network you pass with `--network-id`, or the preferred network saved in your config file. Set the preferred network with [`eero network use`](/commands/network/#eero-network-use).

Every command that prints data accepts `--output table|list|json|yaml|text`. JSON and YAML output wrap the data in a stable envelope with a schema ID, so scripts can depend on it. See [Output formats](/reference/output-formats/).

## The safety model

Commands that change state are classified by risk:

- **Low-risk** writes, such as renaming a device or turning an LED on, run without a prompt.
- **Medium-risk** writes, such as pausing a device or enabling the guest network, ask you to confirm with Y or N.
- **High-risk** writes ask you to type a confirmation phrase. Every write that restarts the mesh asks you to type `REBOOT`.

Several network settings (DNS, DHCP, WPA3, UPnP, IPv6, and others) restart every eero on the network when they change, which drops every device off Wi-Fi and the internet for a few minutes. The command reference marks these commands with <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span>.

You can skip prompts with `--force`. In scripts, pass `--non-interactive` so a command that needs confirmation fails with exit code 8 instead of waiting for input. Most settings writes are also skipped when the setting already has the value you asked for, but some commands, such as `eero network dhcp set` and `eero network reboot`, always write. For the full model, see [Confirmations and safety](/guides/safety/).

## Unofficial project

:::caution[Not affiliated with Eero]
eeroctl is an independent open-source project. It is not affiliated with, endorsed by, or supported by Eero or Amazon. It uses an undocumented cloud API that can change at any time, so a command can stop working without notice. Use it at your own risk, and keep the Eero app available as a fallback.
:::

Accounts that sign in to Eero with Amazon might not be able to sign in to eeroctl directly. [Authentication](/configure/authentication/#accounts-that-sign-in-with-amazon) describes a workaround.

## Next steps

- [Install eeroctl](/installation/).
- Follow the [quick start](/getting-started/quick-start/) to sign in and run your first commands.
- Browse the [command reference](/commands/overview/).
