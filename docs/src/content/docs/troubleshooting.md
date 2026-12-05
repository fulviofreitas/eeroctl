---
title: Troubleshooting
description: Fixes for common eeroctl problems, organized by symptom, covering sign-in and keyring issues, permission and Eero Plus errors, connection failures, write commands, and output that won't parse.
---

Each problem lists the symptom, its cause, and the fix. Every failure also has a fixed exit code; see [Exit codes](/reference/exit-codes/) for the full list. To see what eeroctl is doing, add `--debug` directly after `eero`; see [Get more detail](#get-more-detail).

## Sign-in and sessions

### "Authentication required" or "Session expired" (exit code 3)

**Cause:** No session is stored, or the Eero API rejected the stored session. eeroctl doesn't expire sessions itself; the API decides whether a session is still valid.

**Fix:**

1. Check the session:

   ```bash
   eero auth status
   ```

   The `Status` row shows `Valid`, `Invalid` (the API rejected the session), or `Not authenticated` (nothing is stored).

2. Sign in again:

   ```bash
   eero auth login --force
   ```

In scripts, `eero auth status --check` exits with code 3 in the same situations, so you can check before running other commands.

### "Not authenticated" right after upgrading from 2.x

**Cause:** eeroctl 3.0.0 moved your stored credential to a new format and, in keyring mode, from the cookie file into the keyring. If that move failed, no session is left in either place.

**Fix:**

1. See where the session is, without calling the API:

   ```bash
   eero --output list auth status --offline
   ```

2. If `keyring_available` is `True` and `status` is `stored_not_verified`, the session is in the keyring. Run `eero auth status` without `--offline` to confirm it works.
3. If `keyring_available` is `False` and no cookie file is present, run `eero auth login`. Alternatively, roll back as described in the [migration guide](/project/migration/#roll-back-to-2x).

### Keyring problems on Linux servers

**Cause:** Headless Linux machines and containers often have no running Secret Service, so the system keyring can't hold the session. Recent eero-api versions fall back to the cookie file when they can't verify a keyring write, but a misconfigured keyring backend can still cause sign-in to succeed and later commands to report that you aren't signed in.

**Fix:** Check `eero auth status`. If `Keyring Available` is `No`, either start a Secret Service provider, or store the session in the cookie file explicitly:

```bash
eero auth login --no-keyring
```

### "session comes from EEROCTL_SESSION_TOKEN; unset it to manage stored credentials" (exit code 2)

**Cause:** `EEROCTL_SESSION_TOKEN` is set, and `eero auth login`, `logout`, or `clear` refuse to run while it is.

**Fix:** Unset the variable, then run the command:

```bash
unset EEROCTL_SESSION_TOKEN
eero auth login
```

### Can't sign in with an Amazon-linked account

**Cause:** eeroctl signs in with an email address or phone number and a verification code. Accounts that sign in through Amazon might not be able to complete that flow.

**Fix:** Sign in with a second, standard Eero account that is an admin of your network. See [Accounts that sign in with Amazon](/configure/authentication/#accounts-that-sign-in-with-amazon).

### Start over with credentials

**Cause:** You want to remove every stored credential and preference.

**Fix:**

```bash
eero auth clear --force
```

This removes the session from the keyring and cookie file, deletes `config.json`, and removes the legacy backup if one exists. Then run `eero auth login`.

## Permissions and features

### "Permission denied" (exit code 4)

**Cause:** You're signed in, but your account's role on the network doesn't allow the action (HTTP 403). Admin accounts can't do everything an owner can. The message ends with `(error code: …)` when the API supplies one.

**Fix:** Check your role and what it allows:

```bash
eero network permissions
```

If the action needs the owner, use the owner account or the Eero app. `eero network members invites` is a known case: it prints `Not permitted for this account.` and exits with code 4 on some accounts that can still run `eero network members list`.

### "requires Eero Plus subscription" (exit code 11) or "is not available" (exit code 12)

**Cause:** Exit code 11 means the feature needs Eero Plus, for example activity insights, backup internet, or content filters. Exit code 12 means the eero model or network doesn't have the feature, for example nightlight commands on anything other than a Beacon, which print `Nightlight is only available on Eero Beacon devices`.

**Fix:** Check the subscription with `eero network premium`, and the model's capabilities with `eero network entitlements capabilities`.

### "This client version is blocked by the API" (exit code 13)

**Cause:** The Eero API refuses to talk to this version of the client. Retrying doesn't help.

**Fix:** [Upgrade eeroctl](/installation/#upgrade), which also upgrades eero-api. If the latest release is blocked too, report it to [eero-api](https://github.com/fulviofreitas/eero-api/issues).

## Connections

### No networks found

**Cause:** You aren't signed in, the account has no networks, or the network list is empty for the account you signed in with.

**Fix:**

1. Run `eero auth status` and check that the session is valid and the account is the one you expect.
2. If you use a separate admin account, check that it has accepted the network invitation.
3. Sign in again with `eero auth login --force`.

### "Network error: could not reach the eero API" (exit code 14)

**Cause:** The request never got an answer: a DNS failure, an unreachable host, or a reset connection.

**Fix:** Check your own internet connection. For unreliable links, let eeroctl retry read requests:

```bash
eero --get-retries 3 network list
```

You can also set `EEROCTL_GET_RETRIES=3` or `"get_retries": 3` in `config.json`. Writes are never retried; check a write's result with its read command instead of sending it again.

### "Request timed out" (exit code 7)

**Cause:** The API accepted the connection but didn't answer in time.

**Fix:** Retry once. If it keeps happening, the Eero API is probably degraded; wait a few minutes.

### "Rate limited" (exit code 1)

**Cause:** Too many requests in a short time. eeroctl doesn't retry rate-limited requests itself.

**Fix:** Wait for the time the message suggests, then retry. In loops, add a delay between commands.

## Write commands

### "This write has not been verified against a live network"

**Cause:** eero-api's maintainers haven't confirmed this write against a real network. eeroctl still sends it, and tells you which command shows the result. This is information, not an error; the exit code is 0 if the API accepted the request.

**Fix:** Run the read command named in the note. If the change didn't apply, don't repeat the write in a loop; [open an issue](https://github.com/fulviofreitas/eeroctl/issues) with the command and the read-back output.

### "Applying this change reboots every eero on the network"

**Cause:** The command restarts the mesh. See [Commands that restart the mesh](/guides/network-settings/#commands-that-restart-the-mesh).

**Fix:** Plan for a few minutes without Wi-Fi or internet, starting a few minutes after the command returns. Type `REBOOT` to proceed. `--force` skips the prompt but still prints the warning.

### "Already configured as requested; no change made." (exit code 0)

**Cause:** eeroctl read the current value and it already matched; nothing was written. `eero network dns mode set` says `DNS already configured as requested; no change made.`, and `eero network dns clear` says `DNS is already automatic; no change made.` Some commands, such as `eero network dns caching`, never skip; see [Writes that change nothing](/guides/safety/#writes-that-change-nothing).

**Fix:** Nothing to fix. To write anyway, pass `--force` to the command; SQM commands skip an unchanged write even with `--force`.

### "Write was not applied." (exit code 1)

**Cause:** The API answered the write with an error status.

**Fix:** Run the setting's read command to see the current value. If it didn't change, run the write once more by hand.

### Exit code 8 in a script

**Cause:** The command needed confirmation, and `--non-interactive` was set without `--force`. Nothing changed.

**Fix:** If the script is meant to make that change, add `--force` to the command. See [Confirmations and safety](/guides/safety/#never-prompt-with-non-interactive).

### "No such option: --non-interactive" or another option (exit code 2)

**Cause:** A global-only option, such as `--non-interactive`, `--quiet`, or `--debug`, was placed after the subcommand.

**Fix:** Move it directly after `eero`:

```bash
eero --non-interactive network reboot --force
```

See [Where options can go](/configure/global-options/#where-options-can-go).

### "Invalid input for 'id': must be a single path segment identifier" (exit code 2)

**Cause:** An argument containing `/`, or starting with `http://` or `https://`, is passed to eero-api as an ID, path, or URL, and eero-api rejected it before sending any request.

**Fix:** Pass a plain ID, name, serial number, or MAC address. Copy IDs from `--output json`. A device or eero whose name contains `/` must be addressed by ID, serial number, or MAC address.

## Output

### Colors appear in piped output, or not at all

**Cause:** eeroctl sets its color mode explicitly, so the `NO_COLOR` environment variable isn't reliably honored.

**Fix:** Use `--no-color`, or set `EEROCTL_NO_COLOR=1`:

```bash
eero --no-color network list
```

### jq reports a parse error on `--output json`

**Cause:** Something other than the envelope reached jq. Common reasons:

- stderr was merged into stdout, for example with `2>&1` or a cron capture. Prompts, warnings, and notes go to stderr.
- The list was empty, and the command printed a plain message such as `No devices found`.
- The item wasn't found, and the command printed `… not found` (exit code 5).
- The command was `eero troubleshoot ping` or `trace`, which print a note on stdout before the data.

**Fix:** Keep stderr separate (`2>/dev/null` or `2>>eero.log`), check the exit code before parsing, and treat a parse failure on an empty list as "no results".

### stdout is empty after a write

**Cause:** Most write commands report their result on stderr and print no envelope.

**Fix:** Test the exit code, not the output:

```bash
eero --non-interactive network guest disable --force > /dev/null; echo "exit $?"
```

## Get more detail

Add `--debug` directly after `eero`:

```bash
eero --debug network list
```

This raises only the `eero` and `eeroctl` loggers to debug level. Other libraries stay quiet, so request headers that carry the session token aren't printed, and eero-api masks tokens, email addresses, and phone numbers in its own logs. Review the output before you share it anyway.

If you still can't solve the problem, [open an issue](https://github.com/fulviofreitas/eeroctl/issues) and include the output of `eero --version`, the command you ran, and the exit code.

## Related pages

- [FAQ](/faq/)
- [Exit codes](/reference/exit-codes/)
- [Authentication](/configure/authentication/)
