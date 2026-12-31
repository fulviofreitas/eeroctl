"""LED commands for the Eero CLI.

Commands:
- eero eero led show: Show LED status
- eero eero led on: Turn LED on
- eero eero led off: Turn LED off
- eero eero led brightness: Set LED brightness
- eero eero led cycle: Cycle the LED through a sequence of colors
"""

import asyncio
import sys
from typing import Any

import click
from eero import EeroClient
from rich.panel import Panel

from ...console import escape_data
from ...context import EeroCliContext, get_cli_context
from ...exit_codes import ExitCode
from ...safety import SafetyContext, SafetyError, get_write_spec, require_write_confirmation
from ...transformers import extract_data
from ...utils import run_with_client, write_accepted, write_if_changed
from .base import resolve_eero_identifier


@click.group(name="led")
@click.pass_context
def led_group(ctx: click.Context) -> None:
    """Manage LED settings.

    \b
    Commands:
      show       - Show LED status
      on         - Turn LED on
      off        - Turn LED off
      brightness - Set LED brightness
      cycle      - Cycle the LED through a sequence of colors
    """
    pass


@led_group.command(name="show")
@click.argument("eero_identifier")
@click.pass_context
def led_show(ctx: click.Context, eero_identifier: str) -> None:
    """Show LED status for an Eero node."""
    cli_ctx = get_cli_context(ctx)
    console = cli_ctx.console
    renderer = cli_ctx.renderer

    async def run_cmd() -> None:
        async def get_led(client: EeroClient) -> None:
            # Resolve eero by ID, serial, or name
            with cli_ctx.status(f"Finding Eero '{eero_identifier}'..."):
                resolved_id, eero = await resolve_eero_identifier(
                    client, eero_identifier, cli_ctx.network_id
                )

            if not resolved_id or not eero:
                console.print(f"[red]Eero '{eero_identifier}' not found[/red]")
                console.print("[dim]Try: eero eero list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            eero_id_str = str(resolved_id)

            with cli_ctx.status("Getting LED status..."):
                raw_led = await client.get_led_status(eero_id_str, cli_ctx.network_id)

            led_data = extract_data(raw_led) if isinstance(raw_led, dict) else {}

            if cli_ctx.is_structured_output():
                cli_ctx.render_structured(led_data, "eero.eero.led.show/v1")
            elif cli_ctx.is_list_output():
                renderer.render_text(led_data, "eero.eero.led.show/v1")
            else:
                led_data = escape_data(led_data)
                led_on = led_data.get("led_on", False)
                brightness = led_data.get("led_brightness", 100)

                content = (
                    f"[bold]Status:[/bold] {'[green]On[/green]' if led_on else '[dim]Off[/dim]'}\n"
                    f"[bold]Brightness:[/bold] {brightness}%"
                )
                console.print(Panel(content, title="LED Settings", border_style="blue"))

        await run_with_client(get_led)

    asyncio.run(run_cmd())


@led_group.command(name="on")
@click.argument("eero_identifier")
@click.pass_context
def led_on(ctx: click.Context, eero_identifier: str) -> None:
    """Turn LED on."""
    cli_ctx = get_cli_context(ctx)
    _set_led(cli_ctx, eero_identifier, True)


@led_group.command(name="off")
@click.argument("eero_identifier")
@click.pass_context
def led_off(ctx: click.Context, eero_identifier: str) -> None:
    """Turn LED off."""
    cli_ctx = get_cli_context(ctx)
    _set_led(cli_ctx, eero_identifier, False)


def _set_led(cli_ctx: EeroCliContext, eero_identifier: str, enabled: bool) -> None:
    """Set LED state."""
    console = cli_ctx.console
    action = "on" if enabled else "off"
    spec = get_write_spec(f"eero led {action}")
    cli_ctx.active_write_spec = spec

    try:
        require_write_confirmation(
            spec,
            target=eero_identifier,
            ctx=SafetyContext(force=cli_ctx.force, non_interactive=cli_ctx.non_interactive),
            console=cli_ctx.err_console,
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    async def run_cmd() -> None:
        async def set_led(client: EeroClient) -> None:
            # Resolve eero by ID, serial, or name
            with cli_ctx.status(f"Finding Eero '{eero_identifier}'..."):
                resolved_id, eero = await resolve_eero_identifier(
                    client, eero_identifier, cli_ctx.network_id
                )

            if not resolved_id or not eero:
                console.print(f"[red]Eero '{eero_identifier}' not found[/red]")
                console.print("[dim]Try: eero eero list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            eero_id_str = str(resolved_id)

            async def read() -> bool:
                with cli_ctx.status("Reading current LED status..."):
                    raw_led = await client.get_led_status(eero_id_str, cli_ctx.network_id)
                led_data = extract_data(raw_led) if isinstance(raw_led, dict) else {}
                return bool(led_data.get("led_on", not enabled))

            async def write() -> Any:
                with cli_ctx.status(f"Turning LED {action}..."):
                    return await client.set_led(eero_id_str, enabled, cli_ctx.network_id)

            await write_if_changed(
                read,
                enabled,
                write,
                force=cli_ctx.force,
                console=cli_ctx.err_console,
                read_command=spec.read_command,
            )

        await run_with_client(set_led)

    asyncio.run(run_cmd())


@led_group.command(name="brightness")
@click.argument("eero_identifier")
@click.argument("value", type=click.IntRange(0, 100))
@click.pass_context
def led_brightness(ctx: click.Context, eero_identifier: str, value: int) -> None:
    """Set LED brightness (0-100)."""
    cli_ctx = get_cli_context(ctx)
    console = cli_ctx.console

    spec = get_write_spec("eero led brightness")
    cli_ctx.active_write_spec = spec
    try:
        require_write_confirmation(
            spec,
            target=eero_identifier,
            ctx=SafetyContext(force=cli_ctx.force, non_interactive=cli_ctx.non_interactive),
            console=cli_ctx.err_console,
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    async def run_cmd() -> None:
        async def set_brightness(client: EeroClient) -> None:
            # Resolve eero by ID, serial, or name
            with cli_ctx.status(f"Finding Eero '{eero_identifier}'..."):
                resolved_id, eero = await resolve_eero_identifier(
                    client, eero_identifier, cli_ctx.network_id
                )

            if not resolved_id or not eero:
                console.print(f"[red]Eero '{eero_identifier}' not found[/red]")
                console.print("[dim]Try: eero eero list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            eero_id_str = str(resolved_id)

            async def read() -> int:
                with cli_ctx.status("Reading current LED brightness..."):
                    raw_led = await client.get_led_status(eero_id_str, cli_ctx.network_id)
                led_data = extract_data(raw_led) if isinstance(raw_led, dict) else {}
                brightness = led_data.get("led_brightness")
                return int(brightness) if brightness is not None else -1

            async def write() -> Any:
                with cli_ctx.status(f"Setting LED brightness to {value}%..."):
                    return await client.set_led_brightness(eero_id_str, value, cli_ctx.network_id)

            await write_if_changed(
                read,
                value,
                write,
                force=cli_ctx.force,
                console=cli_ctx.err_console,
                read_command=spec.read_command,
            )

        await run_with_client(set_brightness)

    asyncio.run(run_cmd())


@led_group.command(name="cycle")
@click.argument("eero_identifier")
@click.option("--colors", required=True, help="Comma-separated list of colors")
@click.option("--duration", required=True, help="Total cycle duration")
@click.option("--time-per-color", required=True, help="Time spent on each color")
@click.pass_context
def led_cycle(
    ctx: click.Context,
    eero_identifier: str,
    colors: str,
    duration: str,
    time_per_color: str,
) -> None:
    """Cycle the LED through a sequence of colors.

    \b
    Arguments:
      EERO_IDENTIFIER  Node ID, serial number, or name/location
    """
    cli_ctx = get_cli_context(ctx)
    console = cli_ctx.err_console

    spec = get_write_spec("eero led cycle")
    cli_ctx.active_write_spec = spec
    try:
        require_write_confirmation(
            spec,
            target=eero_identifier,
            ctx=SafetyContext(force=cli_ctx.force, non_interactive=cli_ctx.non_interactive),
            console=cli_ctx.err_console,
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    colors_list = [c.strip() for c in colors.split(",") if c.strip()]

    async def run_cmd() -> None:
        async def cycle(client: EeroClient) -> None:
            with cli_ctx.status(f"Finding Eero '{eero_identifier}'..."):
                resolved_id, eero = await resolve_eero_identifier(
                    client, eero_identifier, cli_ctx.network_id
                )

            if not resolved_id or not eero:
                console.print(f"[red]Eero '{eero_identifier}' not found[/red]")
                console.print("[dim]Try: eero eero list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            # `led_cycle` addresses the eero by its serial, not its id
            # (client.py:3095).
            serial = eero.get("serial")
            if not serial:
                console.print(f"[red]No serial number available for '{eero_identifier}'[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

            with cli_ctx.status("Cycling LED colors..."):
                result = await client.led_cycle(
                    serial,
                    colors=colors_list,
                    duration=duration,
                    time_per_color=time_per_color,
                )

            if write_accepted(result):
                console.print("[bold green]LED cycle started.[/bold green]")
            else:
                console.print("[red]Failed to start LED cycle[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(cycle)

    asyncio.run(run_cmd())
