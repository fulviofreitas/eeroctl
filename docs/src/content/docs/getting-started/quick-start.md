---
title: Quick start
description: Sign in to eeroctl, choose a default network, list your devices and eeros, run a speed test, and get JSON output, in six steps.
---

This guide takes you from a fresh install to your first scripted command. It takes about five minutes and changes nothing on your network except starting a speed test.

## Before you begin

- [Install eeroctl](/installation/) and check that `eero --version` works.
- Have access to the email inbox or phone on your Eero account, to receive a verification code.

## 1. Sign in

Start the sign-in flow and enter your email address or phone number:

```bash
eero auth login
```

Eero sends you a one-time verification code. Type it at the `Verification code` prompt. When you see `Login successful!`, eeroctl has stored your session in the system keyring, so you don't sign in again on this machine.

If your Eero account signs in with Amazon, or you're on a machine without a keyring, read [Authentication](/configure/authentication/) first.

## 2. List your networks

```bash
eero network list
```

The table shows each network's ID, name, status, public IP address, and ISP. Networks you administer for someone else through Multi-Admin appear after the ones you own.

## 3. Choose a default network

At sign-in, eeroctl saves your first network as the preferred network. Commands act on it unless you pass `--network-id`. If you have more than one network, choose the one you want with [`eero network use`](/commands/network/#eero-network-use):

```console
$ eero network use YOUR-NETWORK-ID
Preferred network set to 'Home' (YOUR-NETWORK-ID)
```

To run a single command against another network, add `--network-id` (or `-n`):

```bash
eero network show --network-id YOUR-NETWORK-ID
```

## 4. List devices and eeros

List the devices connected to your network:

```bash
eero device list
```

List the eeros (mesh nodes) that make up the network:

```bash
eero eero list
```

To see one item in detail, pass its ID or name. Devices also accept a MAC address, and eeros accept a serial number or location:

```bash
eero device show YOUR-DEVICE-ID
eero eero show "Living Room"
```

## 5. Run a speed test

Start a speed test from your gateway eero:

```console
$ eero network speedtest run
Speed test started; results in ~1 min via `eero network speedtest history --limit 1`
```

The test runs in the background on the eero. After about a minute, read the result:

```bash
eero network speedtest history --limit 1
```

A speed test is a low-risk write, so it runs without a confirmation prompt.

## 6. Get JSON output

Add `--output json` (or `-o json`) to get machine-readable output. JSON output wraps the data in an envelope with a schema ID and metadata:

```bash
eero device list --output json
```

Pipe it to [jq](https://jqlang.org/) to pick out fields. This lists the name and IP address of every connected device:

```bash
eero device list --output json \
  | jq -r '.data[] | select(.connected) | "\(.display_name)\t\(.ip)"'
```

To make JSON the default, set `default_output` in [`config.json`](/configure/credentials/#configjson) or export `EEROCTL_OUTPUT=json`.

## Next steps

- Learn what each command does in the [guides](/guides/networks/), starting with networks.
- Before you change DNS, DHCP, or security settings, read [Network settings](/guides/network-settings/): some changes restart every eero on the network.
- Write scripts with [Scripting and automation](/guides/scripting/).
- Browse every command in the [command reference](/commands/overview/).
