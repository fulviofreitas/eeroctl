"""SQM (Smart Queue Management) commands for the Eero CLI.

Commands:
- eero network sqm show: Show SQM settings
- eero network sqm enable: Enable SQM
- eero network sqm disable: Disable SQM

Note: `network sqm set` (bandwidth limits) was removed in eero-api 8.0.1 --
`configure_sqm`/`set_sqm_bandwidth`/`set_sqm_auto` have no v8 replacement, the
API exposes no bandwidth fields on SQM.

`get_sqm_settings` returns the whole network envelope; the SQM state is the
boolean ``data.sqm``. `set_sqm` is live-verified as of eero-api 8.4.3 (it sends
``{"sqm": <bool>}``; the earlier query-parameter form was a silent no-op).
"""

import asyncio
import sys
from typing import Any, Optional

import click
from eero import EeroClient
from rich.panel import Panel

from ...context import EeroCliContext, get_cli_context
from ...safety import SafetyContext, SafetyError, get_write_spec, require_write_confirmation
from ...transformers import extract_data
from ...utils import progressive, run_with_client, write_if_changed


@click.group(name="sqm")
@click.pass_context
def sqm_group(ctx: click.Context) -> None:
    """Manage Smart Queue Management (SQM) / QoS settings.

    \b
    Commands:
      show    - Show SQM settings
      enable  - Enable SQM
      disable - Disable SQM

    \b
    Examples:
      eero network sqm show
      eero network sqm enable
    """
    pass


@sqm_group.command(name="show")
@click.pass_context
def sqm_show(ctx: click.Context) -> None:
    """Show SQM settings."""
    cli_ctx = get_cli_context(ctx)
    console = cli_ctx.console
    renderer = cli_ctx.renderer

    async def run_cmd() -> None:
        async def get_sqm(client: EeroClient) -> None:
            with cli_ctx.status("Getting SQM settings..."):
                raw_sqm = await client.get_sqm_settings(cli_ctx.network_id)

            # None (JSON null / "Unknown") when the envelope carries no
            # boolean `sqm` -- never guessed as disabled.
            sqm_data = {"enabled": _sqm_state(raw_sqm)}

            if cli_ctx.is_structured_output():
                cli_ctx.render_structured(sqm_data, "eero.network.sqm.show/v1")
            elif cli_ctx.is_list_output():
                renderer.render_text(sqm_data, "eero.network.sqm.show/v1")
            else:
                shown = {
                    True: "[green]Yes[/green]",
                    False: "[dim]No[/dim]",
                    None: "[dim]Unknown[/dim]",
                }
                content = f"[bold]Enabled:[/bold] {shown[sqm_data['enabled']]}"
                console.print(Panel(content, title="SQM Settings", border_style="blue"))

        await run_with_client(get_sqm)

    asyncio.run(run_cmd())


@sqm_group.command(name="enable")
@click.option("--force", "-f", is_flag=True, help="Skip confirmation")
@click.pass_context
def sqm_enable(ctx: click.Context, force: bool) -> None:
    """Enable SQM."""
    cli_ctx = get_cli_context(ctx)
    _set_sqm_enabled(cli_ctx, True, force)


@sqm_group.command(name="disable")
@click.option("--force", "-f", is_flag=True, help="Skip confirmation")
@click.pass_context
def sqm_disable(ctx: click.Context, force: bool) -> None:
    """Disable SQM."""
    cli_ctx = get_cli_context(ctx)
    _set_sqm_enabled(cli_ctx, False, force)


def _sqm_state(raw: Any) -> Optional[bool]:
    """Return the SQM state from a `get_sqm_settings` envelope, or None if unknown.

    The envelope is the network's own (``{"meta": ..., "data": {..., "sqm":
    <bool>}}``). An older ``{"enabled": <bool>}`` object under ``sqm`` is
    accepted too; anything else is reported as unknown rather than guessed.
    """
    data = extract_data(raw) if isinstance(raw, dict) else None
    if not isinstance(data, dict):
        return None
    value = data.get("sqm")
    if isinstance(value, dict):
        value = value.get("enabled")
    return value if isinstance(value, bool) else None


def _set_sqm_enabled(cli_ctx: EeroCliContext, enable: bool, force: bool) -> None:
    """Enable or disable SQM."""
    action = "enable" if enable else "disable"
    effective_force = force or cli_ctx.force
    spec = get_write_spec(f"network sqm {action}")
    cli_ctx.active_write_spec = spec

    try:
        require_write_confirmation(
            spec,
            target="network",
            ctx=SafetyContext(
                force=effective_force,
                non_interactive=cli_ctx.non_interactive,
                dry_run=cli_ctx.dry_run,
            ),
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    async def run_cmd() -> None:
        async def set_sqm(client: EeroClient) -> None:
            async def read() -> bool:
                with cli_ctx.status("Reading current SQM settings..."):
                    raw_sqm = await client.get_sqm_settings(cli_ctx.network_id)
                current = _sqm_state(raw_sqm)
                # Unknown state: treat as different so the write is sent once.
                return (not enable) if current is None else current

            async def write() -> Any:
                with cli_ctx.status(f"{progressive(action)} SQM..."):
                    return await client.set_sqm(enable, cli_ctx.network_id)

            # `--force` skips the prompt only: re-sending an unchanged SQM
            # toggle has no effect worth a request, so the no-op skip stays.
            await write_if_changed(
                read,
                enable,
                write,
                console=cli_ctx.err_console,
                read_command=spec.read_command,
            )

        await run_with_client(set_sqm)

    asyncio.run(run_cmd())
