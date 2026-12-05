---
title: "eero completion"
description: "Reference for eero completion: print a tab-completion script for Bash, Zsh, or fish, and how to install it. Includes a known issue with the generated scripts and the working alternative."
sidebar:
  label: "completion"
---

The `eero completion` commands print a shell script that adds tab completion for `eero` command
names and options. They make no API calls, need no sign-in, and print the script to stdout so you
can `eval` it or save it to a file. See [Installation](/installation/) for setting up eeroctl
itself, and the [command overview](/commands/overview/) for the commands that completion covers.

:::caution[Known issue: the generated scripts return no completions]
The scripts these commands print use a completion protocol (`_EERO_COMPLETE=complete_bash`,
`complete_zsh`, `complete_fish`) that the Click version eeroctl depends on doesn't answer, so
pressing Tab offers no `eero` completions. Until that's fixed, use the script Click generates
itself, which works for both program names:

```bash
# Bash (add to ~/.bashrc)
eval "$(_EERO_COMPLETE=bash_source eero)"

# Zsh (add to ~/.zshrc)
eval "$(_EERO_COMPLETE=zsh_source eero)"

# fish
_EERO_COMPLETE=fish_source eero > ~/.config/fish/completions/eero.fish
```

For the `eeroctl` program name, use `_EEROCTL_COMPLETE` and `eeroctl` instead.
:::

The scripts that `eero completion` prints register completion for the `eero` program name only,
not for `eeroctl`.

## Commands

| Command | Description |
|---|---|
| [`eero completion bash`](#eero-completion-bash) | Print a Bash completion script. |
| [`eero completion fish`](#eero-completion-fish) | Print a fish completion script. |
| [`eero completion zsh`](#eero-completion-zsh) | Print a Zsh completion script. |

## Reference

### `eero completion bash`

Prints a Bash completion script for `eero` to stdout. Load it from `~/.bashrc` with `eval`, or
save it to a file in your Bash completion directory. See the known issue at the top of this page.

```console title="Synopsis"
eero completion bash [OPTIONS]
```

```bash
# Load in the current shell and from ~/.bashrc
eval "$(eero completion bash)"

# Or save it system-wide
eero completion bash > /etc/bash_completion.d/eero
```

### `eero completion fish`

Prints a fish completion script for `eero` to stdout. Save it in your fish completions directory.
See the known issue at the top of this page.

```console title="Synopsis"
eero completion fish [OPTIONS]
```

```bash
eero completion fish > ~/.config/fish/completions/eero.fish
```

### `eero completion zsh`

Prints a Zsh completion script for `eero` to stdout. Load it from `~/.zshrc` with `eval`, or save
it as `_eero` in a directory on your `fpath`. See the known issue at the top of this page.

```console title="Synopsis"
eero completion zsh [OPTIONS]
```

```bash
# Load from ~/.zshrc
eval "$(eero completion zsh)"

# Or add it to a directory on your fpath
eero completion zsh > ~/.zsh/completions/_eero
```

## Output formats

None of these commands honor `--output`: each one always prints a shell script as plain text, and
there is no JSON or YAML envelope. See [Output formats](/reference/output-formats/).

## Exit codes

| Code | Meaning | Commands on this page |
|---|---|---|
| `0` | The script was printed | All |
| `2` | Click usage error, such as an unknown option | All |

See [Exit codes](/reference/exit-codes/) for the full list.
