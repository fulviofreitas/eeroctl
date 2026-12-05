---
title: "eero account"
description: "Reference for eero account: show account-wide Eero Plus status and change the account holder's name, email, phone number, marketing-email consent, and push-notification settings. These commands act on the account, not on a network."
sidebar:
  label: "account"
---

The `eero account` commands act on the Eero account you're signed in to, not on a single network,
so none of them take `--network-id`. They show the account-wide Eero Plus subscription status and
change the account holder's name, email address, phone number, marketing-email consent, and
push-notification settings. To sign in or check which account you're using, see
[`eero auth`](/commands/auth/) and [Authentication](/configure/authentication/). For per-network
Eero Plus features, see [`eero network premium`](/commands/network/#eero-network-premium).

Every write on this page asks a yes/no question before it changes anything, and prints a note
that the write hasn't been verified against a live network by eero-api, with the command to check
the result. eero-api can also print a `note: unverified write (...)` line to stderr when the write
is sent. Pass `--force` to skip the question; with `--non-interactive` you must pass `--force`.
See [Confirmations and safety](/guides/safety/).

Changing the email address or phone number is a two-step process: `set` asks the Eero API to send
a verification code to the new address or number, and `verify` confirms the change with that code.

## Commands

| Command | Description |
|---|---|
| [`eero account consents`](#eero-account-consents) | Opt in to or out of marketing emails. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account email set`](#eero-account-email-set) | Start an email change by sending a verification code to the new address. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account email verify`](#eero-account-email-verify) | Confirm a pending email change with the verification code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account name set`](#eero-account-name-set) | Set the account holder's name. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account phone set`](#eero-account-phone-set) | Start a phone number change by sending a verification code to the new number. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account phone verify`](#eero-account-phone-verify) | Confirm a pending phone number change with the verification code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |
| [`eero account premium`](#eero-account-premium) | Show the account-wide Eero Plus subscription status. |
| [`eero account push set`](#eero-account-push-set) | Change push-notification settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span> |

## Reference

### `eero account consents`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Opts the account in to marketing emails (`--marketing-emails`) or out of them
(`--no-marketing-emails`). You must pass one of the two; without either, the command prints
`One of --marketing-emails/--no-marketing-emails is required` and exits with code 2 before
prompting.

After you confirm, the command reads the account's current consent. If it already matches, it
prints `Already configured as requested; no change made.` and makes no write. Otherwise it writes
once and prints `Write accepted.` with a hint to verify with `eero auth status`. With `--force`, it
writes even when the consent already matches. If the API doesn't accept the write, it prints
`Write was not applied.` and exits with code 1.

```console title="Synopsis"
eero account consents [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--marketing-emails` / `--no-marketing-emails` | flag | — | Opt in to (`--marketing-emails`) or out of (`--no-marketing-emails`) marketing emails. One of the two is required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the consent already matches; `--no-force` turns a global `--force` back off for this command. |

```bash
eero account consents --no-marketing-emails
eero account consents --marketing-emails --force
```

### `eero account email set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Starts changing the account's email address. After you confirm, the Eero API sends a verification
code to `EMAIL`, and the command prints `Verification code sent to 'you@example.com'.` followed by
a reminder to run [`eero account email verify`](#eero-account-email-verify) with the code. The
change isn't complete until you verify it. The command doesn't check whether the address is
already the account's email.

```console title="Synopsis"
eero account email set [OPTIONS] EMAIL
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `EMAIL` | text | Yes | The new email address. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt. Either this option or the global `--force` is enough; `--no-force` doesn't override a global `--force` here. |

```bash
eero account email set you@example.com
```

### `eero account email verify`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Completes a pending email change with the verification code that
[`eero account email set`](#eero-account-email-set) had the Eero API send. After you confirm, it
submits the code and prints `Email change verified.`. If the API rejects the code, the command
exits with the code the API error maps to (see the table at the end of this page).

```console title="Synopsis"
eero account email verify [OPTIONS] CODE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `CODE` | text | Yes | The verification code sent to the new email address. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt. Either this option or the global `--force` is enough; `--no-force` doesn't override a global `--force` here. |

```bash
eero account email verify 123456
```

### `eero account name set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Sets the account holder's name. After you confirm, the command reads the current name. If it
already matches `NAME`, it prints `Already configured as requested; no change made.` and makes no
write. Otherwise it writes once and prints `Write accepted.` with a hint to verify with
`eero auth status`. With `--force`, it writes even when the name already matches. If the API
doesn't accept the write, it prints `Write was not applied.` and exits with code 1.

```console title="Synopsis"
eero account name set [OPTIONS] NAME
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `NAME` | text | Yes | The new account holder name. Quote it if it contains spaces. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt and writes even when the name already matches; `--no-force` turns a global `--force` back off for this command. |

```bash
eero account name set "Your Name"
```

### `eero account phone set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Starts changing the account's phone number. After you confirm, the Eero API sends a verification
code to `PHONE`, and the command prints `Verification code sent to '+15555550100'.` followed by a
reminder to run [`eero account phone verify`](#eero-account-phone-verify) with the code. The
change isn't complete until you verify it.

```console title="Synopsis"
eero account phone set [OPTIONS] PHONE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `PHONE` | text | Yes | The new phone number, for example in international format (`+15555550100`). |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt. Either this option or the global `--force` is enough; `--no-force` doesn't override a global `--force` here. |

```bash
eero account phone set +15555550100
```

### `eero account phone verify`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Completes a pending phone number change with the verification code that
[`eero account phone set`](#eero-account-phone-set) had the Eero API send. After you confirm, it
submits the code and prints `Phone number change verified.`.

```console title="Synopsis"
eero account phone verify [OPTIONS] CODE
```

| Argument | Type | Required | Description |
|---|---|---|---|
| `CODE` | text | Yes | The verification code sent to the new phone number. |

| Option | Type | Default | Description |
|---|---|---|---|
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt. Either this option or the global `--force` is enough; `--no-force` doesn't override a global `--force` here. |

```bash
eero account phone verify 123456
```

### `eero account premium`

Shows the account-wide Eero Plus (premium) subscription status. The response is shown as returned
by the Eero API. In `table`, `list`, and `text` output, values under sensitive-looking keys are
replaced with `<redacted>`; `json` and `yaml` output the full payload.

```console title="Synopsis"
eero account premium [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` after the command name.

```bash
eero account premium
eero account premium --output json
```

### `eero account push set`

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--confirm" title="Asks for confirmation; needs --force with --non-interactive">confirm</span>

Changes push-notification settings. Pass each setting as `--set KEY=VALUE`, where `VALUE` is
`true`, `false`, `1`, or `0` (case-insensitive). eeroctl sends the keys to the Eero API as given
and doesn't check key names. Values are parsed before the prompt: a missing `--set`, a pair
without `=`, an empty key, or any other value exits with code 2. If you repeat a key, the last
value wins.

No read exists for the current push settings, so the command always writes after you confirm. On
success it prints `Push-notification settings updated.`.

```console title="Synopsis"
eero account push set [OPTIONS]
```

| Option | Type | Default | Description |
|---|---|---|---|
| `--set` | `KEY=VALUE` | — | A setting to change; `VALUE` is `true`, `false`, `1`, or `0`. Repeatable. At least one is required. |
| `--force`, `-y` / `--no-force` | flag | inherits the global `--force` | `--force` skips the confirmation prompt; `--no-force` turns a global `--force` back off for this command. |

```bash
eero account push set --set YOUR-SETTING-KEY=false
eero account push set --set YOUR-SETTING-KEY=true --set YOUR-OTHER-KEY=false --force
```

## Output formats

Only `eero account premium` honors `--output` (`table`, `list`, `json`, `yaml`, `text`). In `json`
and `yaml`, the data is wrapped in the standard envelope:

| Command | `schema` |
|---|---|
| `eero account premium` | `eero.account.premium/v1` |

The write commands (`consents`, `email set`, `email verify`, `name set`, `phone set`,
`phone verify`, `push set`) don't take a local `--output` option and ignore the global one: they
print status messages to stderr and nothing to stdout. See
[Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success, including "already configured; no change made" | All |
| `1` | The API didn't accept the write, or an unexpected or rate-limit error | All |
| `2` | Invalid usage: no `--marketing-emails`/`--no-marketing-emails` (`consents`), a missing or malformed `--set` pair (`push set`), an invalid value the API rejects, or a Click usage error | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | The API reported that a resource wasn't found | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `8` | Confirmation declined, or `--non-interactive` without `--force` | All except `premium` |
| `12` | The feature isn't available | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

See [Exit codes](/reference/exit-codes/) for the full list.
