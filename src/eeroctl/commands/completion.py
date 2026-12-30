"""Shell completion commands for the Eero CLI.

Commands:
- eero completion bash: Generate bash completion
- eero completion zsh: Generate zsh completion
- eero completion fish: Generate fish completion
"""

import click
from click.shell_completion import get_completion_class

from ..context import ensure_cli_context

# Fixed rather than taken from ctx.info_name, which differs under CliRunner or
# `python -m`: the script must complete the installed `eero` command.
_PROG_NAME = "eero"
_COMPLETE_VAR = "_EERO_COMPLETE"


def _echo_completion_script(ctx: click.Context, shell: str) -> None:
    """Print Click's completion script for *shell* to stdout."""
    comp_cls = get_completion_class(shell)
    if comp_cls is None:  # not expected: bash, zsh and fish are built into Click
        raise click.ClickException(f"Click has no completion support for {shell}.")
    root = ctx.find_root().command
    click.echo(comp_cls(root, {}, _PROG_NAME, _COMPLETE_VAR).source())


@click.group(name="completion")
@click.pass_context
def completion_group(ctx: click.Context) -> None:
    """Generate shell completion scripts.

    \b
    Supported shells:
      bash  - Bash completion
      zsh   - Zsh completion
      fish  - Fish completion

    \b
    Installation:
      # Bash (add to ~/.bashrc)
      eval "$(eero completion bash)"

      # Zsh (add to ~/.zshrc)
      eval "$(eero completion zsh)"

      # Fish (add to ~/.config/fish/completions/eero.fish)
      eero completion fish > ~/.config/fish/completions/eero.fish
    """
    ensure_cli_context(ctx)


@completion_group.command(name="bash")
@click.pass_context
def completion_bash(ctx: click.Context) -> None:
    """Generate bash completion script.

    \b
    Usage:
      # Add to ~/.bashrc:
      eval "$(eero completion bash)"

      # Or source from file:
      eero completion bash > /etc/bash_completion.d/eero
    """
    _echo_completion_script(ctx, "bash")


@completion_group.command(name="zsh")
@click.pass_context
def completion_zsh(ctx: click.Context) -> None:
    """Generate zsh completion script.

    \b
    Usage:
      # Add to ~/.zshrc:
      eval "$(eero completion zsh)"

      # Or add to a directory on your fpath (before compinit runs):
      eero completion zsh > ~/.zsh/completions/_eero
    """
    _echo_completion_script(ctx, "zsh")


@completion_group.command(name="fish")
@click.pass_context
def completion_fish(ctx: click.Context) -> None:
    """Generate fish completion script.

    \b
    Usage:
      # Save to fish completions directory:
      eero completion fish > ~/.config/fish/completions/eero.fish
    """
    _echo_completion_script(ctx, "fish")
