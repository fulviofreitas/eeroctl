---
title: Installation
description: Install eeroctl with Homebrew, pip, uv, or pipx, or from source; verify the install, upgrade, uninstall, and set up shell completion. Requires Python 3.12 or later.
---

eeroctl is a Python package published on PyPI as `eeroctl`. It requires **Python 3.12 or later** and installs two identical commands, `eero` and `eeroctl`. The examples on this site use `eero`.

Installing eeroctl also installs its dependencies: [eero-api](https://eero-api-docs.pages.dev/) (pinned to an exact version), Click, Rich, and PyYAML.

## Install eeroctl

Choose one method. If you only want the command on your `PATH`, Homebrew, uv, or pipx keeps eeroctl in its own isolated environment.

### Homebrew

On macOS or Linux with [Homebrew](https://brew.sh/), install from the eeroctl tap:

```bash
brew install fulviofreitas/eeroctl/eeroctl
```

### uv

With [uv](https://docs.astral.sh/uv/), install eeroctl as a tool:

```bash
uv tool install eeroctl
```

### pipx

With [pipx](https://pipx.pypa.io/):

```bash
pipx install eeroctl
```

### pip

With pip, install into a virtual environment or your user site:

```bash
pip install eeroctl
```

### From source

To run the latest unreleased code, clone the repository.

With uv:

```bash
git clone https://github.com/fulviofreitas/eeroctl.git
cd eeroctl
uv sync
uv run eero --help
```

With pip in a virtual environment:

```bash
git clone https://github.com/fulviofreitas/eeroctl.git
cd eeroctl
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
eero --help
```

If you plan to change the code, follow the development setup in [Contributing](/project/contributing/) instead.

## Verify the installation

Print the eeroctl version, the Python version, and the eero-api version:

```bash
eero --version
```

The output has three lines:

```console
eero VERSION
Python PYTHON-VERSION
eero-api EERO-API-VERSION
```

Include this output when you report a bug.

## Upgrade

Use the same tool you installed with:

| Method | Command |
| --- | --- |
| Homebrew | `brew upgrade eeroctl` |
| uv | `uv tool upgrade eeroctl` |
| pipx | `pipx upgrade eeroctl` |
| pip | `pip install --upgrade eeroctl` |
| Source | `git pull`, then `uv sync` or `pip install -e .` |

Your session and config file are stored outside the package, so upgrading keeps you signed in. Before you upgrade across a major version, read the [migration guide](/project/migration/) and the [changelog](https://github.com/fulviofreitas/eeroctl/blob/master/CHANGELOG.md).

## Uninstall

1. Optional: remove your stored session and config file:

   ```bash
   eero auth clear
   ```

   Uninstalling the package does not remove them. See [Credentials and config files](/configure/credentials/) for where they live.

2. Remove the package with the tool you installed it with:

   | Method | Command |
   | --- | --- |
   | Homebrew | `brew uninstall eeroctl` |
   | uv | `uv tool uninstall eeroctl` |
   | pipx | `pipx uninstall eeroctl` |
   | pip | `pip uninstall eeroctl` |

## Set up shell completion

Click, the framework eeroctl is built on, generates completion for bash, zsh, and fish. Add the line for your shell to its startup file:

| Shell | Startup file | Line to add |
| --- | --- | --- |
| bash | `~/.bashrc` | `eval "$(_EERO_COMPLETE=bash_source eero)"` |
| zsh | `~/.zshrc` | `eval "$(_EERO_COMPLETE=zsh_source eero)"` |
| fish | `~/.config/fish/config.fish` | `_EERO_COMPLETE=fish_source eero \| source` |

Open a new shell for the change to take effect.

:::caution[Known issue]
The scripts printed by the built-in [`eero completion`](/commands/completion/) command don't work with the Click version eeroctl uses: they set `_EERO_COMPLETE=complete_bash` (and the zsh and fish equivalents), which Click 8.3 ignores. Use the lines above instead.
:::

## Next steps

Sign in and run your first commands with the [quick start](/getting-started/quick-start/).
