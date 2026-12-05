---
title: "eero network entitlements"
description: "Reference for eero network entitlements: read the premium features the network is entitled to, the features available through an upgrade, and the per-model capabilities of its eeros. All three commands are read-only."
sidebar:
  label: "entitlements"
---

The `eero network entitlements` commands are read-only views of what the network can do: the
premium (Eero Plus) features it's entitled to, the features an upgrade would add, and which
features each eero model supports. Use them to find out why a command exits with code 11 (Eero Plus
required) or 12 (feature not available). For the subscription status itself, see
[`eero network premium`](/commands/network/#eero-network-premium). For task-oriented walkthroughs,
see [Networks](/guides/networks/) and [Network settings](/guides/network-settings/).

Each command shows the response as the API returns it. In `table`, `list`, and `text` output,
values under sensitive-looking keys are replaced with `<redacted>`; `json` and `yaml` output the
full payload.

## Commands

| Command | Description |
|---|---|
| [`eero network entitlements capabilities`](#eero-network-entitlements-capabilities) | Show which features each eero model on the network supports.  |
| [`eero network entitlements show`](#eero-network-entitlements-show) | Show the premium features the network is entitled to.  |
| [`eero network entitlements upsell`](#eero-network-entitlements-upsell) | Show the features available through an upgrade.  |

## Reference

### `eero network entitlements capabilities`

Shows the feature capabilities of each eero model on the network, as the API returns them.

```console title="Synopsis"
eero network entitlements capabilities [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network entitlements capabilities
eero network entitlements capabilities --output json
```

### `eero network entitlements show`

Shows the premium features the network is entitled to, as the API returns them.
[`eero troubleshoot doctor`](/commands/troubleshoot/#eero-troubleshoot-doctor) reads the same data
for its premium check.

```console title="Synopsis"
eero network entitlements show [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network entitlements show
eero network entitlements show --network-id YOUR-NETWORK-ID --output yaml
```

### `eero network entitlements upsell`

Shows the features the network could get through an upgrade, as the API returns them.

```console title="Synopsis"
eero network entitlements upsell [OPTIONS]
```

Also accepts the [global options](/configure/global-options/) `--output`/`-o` and `--network-id`/`-n` after the command name.

```bash
eero network entitlements upsell --output json
```

## Output formats

All three commands honor `--output` (`table`, `list`, `json`, `yaml`, `text`) and use these
`schema` identifiers in `json` and `yaml`:

| Command | `schema` |
|---|---|
| `eero network entitlements show` | `eero.network.entitlements.show/v1` |
| `eero network entitlements upsell` | `eero.network.entitlements.upsell/v1` |
| `eero network entitlements capabilities` | `eero.network.entitlements.capabilities/v1` |

See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | Success | All |
| `1` | An unexpected or rate-limit error | All |
| `2` | Invalid usage | All |
| `3` | Not signed in or the session token expired | All |
| `4` | The API denied permission | All |
| `5` | Not found, for example an unknown network ID | All |
| `6` | The API reported a conflict | All |
| `7` | The request timed out | All |
| `11` | Eero Plus required | All |
| `12` | The feature isn't available on this network | All |
| `13` | The API blocked this client version | All |
| `14` | Could not reach the Eero API | All |

These commands never prompt, so they don't return code 8. See
[Exit codes](/reference/exit-codes/) for the full list.
