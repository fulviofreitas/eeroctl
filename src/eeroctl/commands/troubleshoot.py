"""Troubleshooting commands for the Eero CLI.

Commands:
- eero troubleshoot connectivity: Check connectivity
- eero troubleshoot ping: Ping a host
- eero troubleshoot trace: Traceroute to a host
- eero troubleshoot doctor: Run diagnostic checks
- eero troubleshoot diagnostics run: Run network diagnostics
"""

import sys
from typing import Optional

import click
from eero import EeroClient
from eero.exceptions import EeroException
from rich.panel import Panel
from rich.table import Table

from ..console import escape_data
from ..context import ensure_cli_context
from ..exit_codes import ExitCode
from ..options import apply_options, force_option, network_option, output_option
from ..safety import SafetyContext, SafetyError, get_write_spec, require_write_confirmation
from ..transformers import (
    extract_data,
    extract_devices,
    extract_eeros,
    normalize_device,
    normalize_eero,
    normalize_network,
)
from ..utils import with_client, write_accepted

DoctorCheck = tuple[str, str, str]

# What a doctor check that normalizes a response reports as a failed check
# rather than a crash: an SDK/transport failure, or an AttributeError from a
# transformer handed a payload whose `data` (or a field it reads) is not the
# JSON type the API documents, e.g. a string where an object belongs. It is the
# only exception those transformers raise for such input (the tests sweep
# malformed shapes to prove it); anything else is a bug and propagates. The
# diagnostics and Eero Plus checks read nothing that can raise on the dict
# envelope the SDK returns, so they catch EeroException alone.
_PARSED_CHECK_ERRORS = (EeroException, AttributeError)


def _get_network_status(network: dict) -> str:
    """Extract status from network dict."""
    status = network.get("status", "unknown")
    if isinstance(status, dict):
        status = status.get("status", "unknown")
    return str(status).lower()


@click.group(name="troubleshoot")
@click.pass_context
def troubleshoot_group(ctx: click.Context) -> None:
    """Troubleshooting and diagnostics.

    \b
    Commands:
      connectivity - Check network connectivity
      ping         - Ping a target host
      trace        - Traceroute to target
      doctor       - Run diagnostic checks
      diagnostics  - Run network diagnostics (write)

    \b
    Examples:
      eero troubleshoot connectivity
      eero troubleshoot ping --target 8.8.8.8
      eero troubleshoot doctor
    """
    ensure_cli_context(ctx)


@troubleshoot_group.command(name="connectivity")
@output_option
@network_option
@click.pass_context
@with_client
async def troubleshoot_connectivity(
    ctx: click.Context, client: EeroClient, output: Optional[str], network_id: Optional[str]
) -> None:
    """Check network connectivity status."""
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    with cli_ctx.status("Checking connectivity..."):
        raw_network = await client.get_network(cli_ctx.network_id)
        raw_diagnostics = await client.get_diagnostics(cli_ctx.network_id)

    network = normalize_network(extract_data(raw_network))
    diagnostics = extract_data(raw_diagnostics) if isinstance(raw_diagnostics, dict) else {}

    if cli_ctx.is_structured_output():
        data = {
            "network_status": network.get("status"),
            "public_ip": network.get("public_ip"),
            "isp": network.get("isp_name"),
            "diagnostics": diagnostics,
        }
        cli_ctx.render_structured(data, "eero.troubleshoot.connectivity/v1")
    else:
        network = escape_data(network)
        status = network.get("status", "unknown")
        if "online" in status.lower() or "connected" in status.lower():
            status_display = f"[green]{status}[/green]"
        elif "offline" in status.lower():
            status_display = f"[red]{status}[/red]"
        else:
            status_display = f"[yellow]{status}[/yellow]"

        content = (
            f"[bold]Status:[/bold] {status_display}\n"
            f"[bold]Public IP:[/bold] {network.get('public_ip') or 'N/A'}\n"
            f"[bold]ISP:[/bold] {network.get('isp_name') or 'N/A'}"
        )

        # Add health info if available
        health = network.get("health", {})
        if health and isinstance(health, dict):
            internet_status = health.get("internet", {}).get("status", "Unknown")
            content += f"\n[bold]Internet Status:[/bold] {internet_status}"

        console.print(Panel(content, title="Connectivity Status", border_style="blue"))


@troubleshoot_group.command(name="ping")
@click.option("--target", "-t", required=True, help="Target host or IP")
@click.option("--from", "from_eero", help="Eero node to ping from (ID or name)")
@output_option
@network_option
@click.pass_context
@with_client
async def troubleshoot_ping(
    ctx: click.Context,
    client: EeroClient,
    target: str,
    from_eero: Optional[str],
    output: Optional[str],
    network_id: Optional[str],
) -> None:
    """Ping a target host.

    Note: This is a placeholder - actual ping functionality
    depends on Eero API support.

    \b
    Options:
      --target, -t  Target host or IP (required)
      --from        Eero node to ping from
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    console.print(
        "[yellow]Note: Direct ping functionality may not be available in Eero API[/yellow]"
    )
    console.print(f"[dim]Target: {target}[/dim]")
    if from_eero:
        console.print(f"[dim]From: {from_eero}[/dim]")

    with cli_ctx.status("Running diagnostics..."):
        raw_diagnostics = await client.get_diagnostics(cli_ctx.network_id)

    diagnostics = extract_data(raw_diagnostics) if isinstance(raw_diagnostics, dict) else {}

    if cli_ctx.is_structured_output():
        cli_ctx.render_structured(
            {
                "target": target,
                "from_eero": from_eero,
                "note": "Direct ping not available via API",
                "diagnostics": diagnostics,
            },
            "eero.troubleshoot.ping/v1",
        )
    else:
        console.print(
            Panel(
                f"[bold]Target:[/bold] {escape_data(target)}\n"
                f"[bold]From:[/bold] {escape_data(from_eero) or 'gateway'}\n\n"
                "[dim]Ping results would appear here if API supports it.[/dim]\n"
                "[dim]Use `eero troubleshoot doctor` for full diagnostics.[/dim]",
                title="Ping",
                border_style="blue",
            )
        )


@troubleshoot_group.command(name="trace")
@click.option("--target", "-t", required=True, help="Target host or IP")
@click.option("--from", "from_eero", help="Eero node to trace from (ID or name)")
@output_option
@network_option
@click.pass_context
@with_client
async def troubleshoot_trace(
    ctx: click.Context,
    client: EeroClient,
    target: str,
    from_eero: Optional[str],
    output: Optional[str],
    network_id: Optional[str],
) -> None:
    """Traceroute to a target host.

    Note: This is a placeholder - actual traceroute functionality
    depends on Eero API support.

    \b
    Options:
      --target, -t  Target host or IP (required)
      --from        Eero node to trace from
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    console.print(
        "[yellow]Note: Direct traceroute functionality may not be available in Eero API[/yellow]"
    )
    console.print(f"[dim]Target: {target}[/dim]")

    with cli_ctx.status("Running diagnostics..."):
        _ = await client.get_diagnostics(cli_ctx.network_id)
        raw_routing = await client.get_routing(cli_ctx.network_id)

    routing = extract_data(raw_routing) if isinstance(raw_routing, dict) else {}

    if cli_ctx.is_structured_output():
        cli_ctx.render_structured(
            {
                "target": target,
                "from_eero": from_eero,
                "note": "Direct traceroute not available via API",
                "routing": routing,
            },
            "eero.troubleshoot.trace/v1",
        )
    else:
        console.print(
            Panel(
                f"[bold]Target:[/bold] {escape_data(target)}\n"
                f"[bold]From:[/bold] {escape_data(from_eero) or 'gateway'}\n\n"
                "[dim]Traceroute results would appear here if API supports it.[/dim]\n"
                "[dim]Use `eero network routing` for routing information.[/dim]",
                title="Traceroute",
                border_style="blue",
            )
        )


@troubleshoot_group.command(name="doctor")
@output_option
@network_option
@click.pass_context
@with_client
async def troubleshoot_doctor(
    ctx: click.Context, client: EeroClient, output: Optional[str], network_id: Optional[str]
) -> None:
    """Run diagnostic checks on the network.

    Performs a comprehensive health check of your Eero network
    including connectivity, mesh health, and configuration.
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    with cli_ctx.status("Running diagnostics..."):
        checks = [
            await _check_network_status(client, cli_ctx.network_id),
            await _check_mesh_nodes(client, cli_ctx.network_id),
            await _check_connected_devices(client, cli_ctx.network_id),
            await _check_diagnostics_api(client, cli_ctx.network_id),
            await _check_eero_plus(client, cli_ctx.network_id),
        ]

    overall = "fail" if any(s == "fail" for _, s, _ in checks) else "pass"

    if cli_ctx.is_structured_output():
        data = {
            "checks": [
                {"name": name, "status": status, "message": msg} for name, status, msg in checks
            ],
            "overall": overall,
        }
        cli_ctx.render_structured(data, "eero.troubleshoot.doctor/v1")
    else:
        console.print(_build_doctor_table(checks))

        has_warnings = any(s == "warn" for _, s, _ in checks)

        if overall == "fail":
            console.print("\n[bold red]⚠ Issues detected. Review the checks above.[/bold red]")
        elif has_warnings:
            console.print("\n[bold yellow]⚠ Some warnings detected.[/bold yellow]")
        else:
            console.print("\n[bold green]✓ All checks passed![/bold green]")

    if overall == "fail":
        sys.exit(ExitCode.GENERIC_ERROR)


async def _check_network_status(client: EeroClient, network_id: Optional[str]) -> DoctorCheck:
    """Check that the network reports an online/connected status."""
    try:
        raw_network = await client.get_network(network_id)
        network = normalize_network(extract_data(raw_network))
        status = network.get("status", "unknown")
        if "online" in status.lower() or "connected" in status.lower():
            return ("Network Status", "pass", status)
        return ("Network Status", "fail", status)
    except _PARSED_CHECK_ERRORS as e:
        return ("Network Status", "fail", str(e))


async def _check_mesh_nodes(client: EeroClient, network_id: Optional[str]) -> DoctorCheck:
    """Check how many mesh nodes are online."""
    try:
        raw_eeros = await client.get_eeros(network_id)
        eeros = extract_eeros(raw_eeros)
        normalized_eeros = [normalize_eero(e) for e in eeros]
        online_count = sum(1 for e in normalized_eeros if e.get("status") == "green")
        total_count = len(normalized_eeros)
        if online_count == total_count:
            return ("Mesh Nodes", "pass", f"{online_count}/{total_count} online")
        if online_count > 0:
            return ("Mesh Nodes", "warn", f"{online_count}/{total_count} online")
        return ("Mesh Nodes", "fail", f"0/{total_count} online")
    except _PARSED_CHECK_ERRORS as e:
        return ("Mesh Nodes", "fail", str(e))


async def _check_connected_devices(client: EeroClient, network_id: Optional[str]) -> DoctorCheck:
    """Count the connected devices on the network."""
    try:
        raw_devices = await client.get_devices(network_id)
        devices = extract_devices(raw_devices)
        normalized_devices = [normalize_device(d) for d in devices]
        connected = sum(1 for d in normalized_devices if d.get("connected"))
        return ("Connected Devices", "info", f"{connected} devices")
    except _PARSED_CHECK_ERRORS as e:
        return ("Connected Devices", "warn", str(e))


async def _check_diagnostics_api(client: EeroClient, network_id: Optional[str]) -> DoctorCheck:
    """Check whether the diagnostics endpoint is reachable."""
    try:
        _ = await client.get_diagnostics(network_id)
        return ("Diagnostics API", "pass", "Available")
    except EeroException:
        return ("Diagnostics API", "warn", "Not available")


async def _check_eero_plus(client: EeroClient, network_id: Optional[str]) -> DoctorCheck:
    """Report Eero Plus status from the entitlement features."""
    # Check premium status via entitlements (get_entitlement_features,
    # client.py:2292). `is_premium(nid)` never existed on any SDK version
    # (migration plan §1.3/§4, "replaces the dead is_premium in
    # troubleshoot doctor"); the shape of `data` is undocumented, so this
    # only checks for any truthy premium-ish flag rather than assuming a
    # specific key.
    try:
        raw_entitlements = await client.get_entitlement_features(network_id)
        entitlements_data = extract_data(raw_entitlements)
        is_premium = isinstance(entitlements_data, dict) and any(
            bool(value)
            for key, value in entitlements_data.items()
            if any(hint in key.lower() for hint in ("premium", "eero_plus", "plus"))
        )
        return ("Eero Plus", "info", "Active" if is_premium else "Not active")
    except EeroException:
        return ("Eero Plus", "info", "Unknown")


def _build_doctor_table(checks: list[DoctorCheck]) -> Table:
    """Render the doctor checks as a health-check table."""
    table = Table(title="Network Health Check")
    table.add_column("Check", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Details")

    for name, status, message in escape_data(checks):
        if status == "pass":
            status_display = "[green]✓ PASS[/green]"
        elif status == "fail":
            status_display = "[red]✗ FAIL[/red]"
        elif status == "warn":
            status_display = "[yellow]⚠ WARN[/yellow]"
        else:
            status_display = "[blue]ℹ INFO[/blue]"

        table.add_row(name, status_display, message)

    return table


@troubleshoot_group.group(name="diagnostics")
@click.pass_context
def diagnostics_group(ctx: click.Context) -> None:
    """Run network diagnostics.

    \b
    Commands:
      run - Run network diagnostics
    """
    pass


@diagnostics_group.command(name="run")
@click.option("--device", help="Device id/MAC/name to focus diagnostics on")
@click.option("--symptom", help="Symptom identifier")
@force_option
@network_option
@click.pass_context
@with_client
async def diagnostics_run(
    ctx: click.Context,
    client: EeroClient,
    device: Optional[str],
    symptom: Optional[str],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Run network diagnostics.

    \b
    Options:
      --device TEXT   Device id/MAC/name to focus diagnostics on
      --symptom TEXT  Symptom identifier
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    spec = get_write_spec("troubleshoot diagnostics run")
    cli_ctx.active_write_spec = spec
    try:
        require_write_confirmation(
            spec,
            target="network",
            ctx=SafetyContext(
                force=cli_ctx.force,
                non_interactive=cli_ctx.non_interactive,
                dry_run=cli_ctx.dry_run,
            ),
            console=cli_ctx.err_console,
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    with cli_ctx.status("Running diagnostics..."):
        result = await client.run_diagnostics(cli_ctx.network_id, device=device, symptom=symptom)

    if write_accepted(result):
        console.print("[bold green]Diagnostics run started.[/bold green]")
    else:
        console.print("[red]Failed to run diagnostics[/red]")
        sys.exit(ExitCode.GENERIC_ERROR)
