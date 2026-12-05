---
title: FAQ
description: Answers to common questions about eeroctl, including whether it's official, what it needs, how it stores your session, multiple accounts and networks, mesh restarts, and how it relates to eero-api.
---

## Is eeroctl an official Eero product?

No. eeroctl is an independent open-source project, not affiliated with or endorsed by Eero or Amazon. It uses the same undocumented cloud API as the Eero app, which can change without notice. See [Introduction](/getting-started/introduction/#unofficial-project).

## What's the difference between eeroctl and eero-api?

eeroctl is built on [eero-api](https://eero-api-docs.pages.dev/), an asynchronous Python SDK for the Eero API. eero-api handles sign-in, session storage, and HTTP requests. eeroctl adds the command line: tables, JSON and YAML output, confirmation prompts, and exit codes. Use eeroctl from a shell or script; use eero-api to write your own Python program.

## Why are there two commands, `eero` and `eeroctl`?

They're the same program installed under two names. Use whichever you prefer. This site uses `eero`.

## What do I need to run it?

Python 3.12 or later, and an Eero account you can sign in to with an email address or phone number. See [Installation](/installation/).

## Do I need Eero Plus?

No, for most commands. Activity insights, app blocking, per-profile domain rules and content filters, and backup internet need an Eero Plus subscription. Without one, those commands exit with code 11.

## Does eeroctl store my password?

There is no Eero password to store; you sign in with a one-time verification code. eeroctl stores the resulting session token in your system keyring, or in `cookies.json` if you sign in with `--no-keyring`. See [Credentials and config files](/configure/credentials/).

## My account signs in with Amazon. Can I use eeroctl?

Maybe not directly. Use a second, standard Eero account with admin access to your network. See [Accounts that sign in with Amazon](/configure/authentication/#accounts-that-sign-in-with-amazon).

## How do I use eeroctl with more than one network?

Set a default with `eero network use YOUR-NETWORK-ID`, and pass `--network-id` to target another network for one command. See [Networks](/guides/networks/#choose-the-network-to-act-on).

## How do I use more than one Eero account?

Give each account its own config directory with `EEROCTL_CONFIG_DIR`, and sign in once in each. With keyring storage, all directories share one keyring entry, so sign in with `--no-keyring` to keep the sessions apart:

```bash
EEROCTL_CONFIG_DIR=~/.config/eeroctl-work eero auth login --no-keyring
EEROCTL_CONFIG_DIR=~/.config/eeroctl-work eero network list
```

## Why does changing DNS restart my whole network?

Eero applies DNS, DHCP, and several security settings by restarting every eero in the mesh. eeroctl can't avoid that; it warns you and asks you to type `REBOOT` first. See [Network settings](/guides/network-settings/#commands-that-restart-the-mesh).

## Can I cancel a mesh restart after confirming?

No. Once the API accepts the change, the restart happens a few minutes later. Read the setting first, and confirm only when you're ready for the outage.

## Is there a dry-run mode?

No. To see what a write would do, read the current value with the setting's `show` command. Many writes also skip the change when the value already matches.

## Why didn't my write do anything?

Either the setting already had that value (eeroctl prints `Already configured as requested; no change made.`), or the write is one that hasn't been verified against a live network. Check with the read command eeroctl names. See [Confirmations and safety](/guides/safety/#writes-that-change-nothing).

## Can I use eeroctl in cron or CI?

Yes. Use `--non-interactive`, `--output json`, and `EEROCTL_SESSION_TOKEN`. See [Scripting and automation](/guides/scripting/) and the [CI example](/configure/environment-variables/#example-run-eeroctl-in-ci).

## Does it work on Windows?

eeroctl is a Python package and stores its config in `%APPDATA%\eeroctl` on Windows. The examples on this site use a POSIX shell; adapt quoting and variables for PowerShell.

## Can an AI agent use eeroctl?

Yes. See [Use with AI agents](/project/ai-agents/) for the machine-readable docs and the rules an agent should follow.

## Where do I report a bug or request a feature?

Open an issue on [GitHub](https://github.com/fulviofreitas/eeroctl/issues). Include the output of `eero --version`, the command you ran, and its exit code. If the problem is in the Eero API itself, it might belong in [eero-api](https://github.com/fulviofreitas/eero-api/issues).
