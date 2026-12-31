"""Base network commands for the Eero CLI.

Commands:
- eero network list: List all networks
- eero network use: Set preferred network
- eero network show: Show network details
- eero network rename: Rename network
- eero network premium: Check Eero Plus status
- eero network password set: Set the network password
- eero network password clear: Clear the network password
- eero network reboot: Reboot every eero on the network
"""

import asyncio
import sys
from typing import Literal, Optional

import click
from eero import EeroClient
from eero.exceptions import EeroException
from rich.panel import Panel
from rich.table import Table

from ...console import escape_data
from ...context import ensure_cli_context, get_cli_context
from ...exit_codes import ExitCode
from ...formatting.generic import mask_secrets, redact_sensitive
from ...options import apply_options, force_option, network_option, output_option
from ...output import OutputFormat
from ...safety import (
    SafetyContext,
    SafetyError,
    get_write_spec,
    reject_masked_password,
    require_write_confirmation,
)
from ...transformers import extract_id_from_url, extract_networks
from ...transformers.network import extract_network, normalize_network
from ...utils import run_with_client, set_preferred_network, write_accepted


@click.group(name="network")
@click.pass_context
def network_group(ctx: click.Context) -> None:
    """Manage network settings.

    \b
    Commands:
      list      - List all networks
      use       - Set preferred network
      show      - Show network details
      rename    - Rename network (SSID)
      premium   - Check Eero Plus status
      password  - Manage the network password
      reboot    - Reboot every eero on the network
      dns       - DNS settings
      security  - Security settings
      sqm       - SQM/QoS settings
      guest     - Guest network
      backup    - Backup network (Eero Plus)
      speedtest - Speed tests
      forwards  - Port forwarding
      dhcp      - DHCP settings
      routing   - Routing information
      thread    - Thread protocol
      support   - Support bundle
      entitlements - Premium entitlements and device capabilities
      events    - Recent app events
      scan      - Channel/neighbour scan
      channels  - Wi-Fi channel utilization
      permissions - Caller's role and per-capability permissions
      notifications - Notification settings and history
      members   - Network members and pending invites
      wpa3      - Per-band WPA3 mode (read-only in phase A)
      power-saving - Power-saving schedules (read-only in phase A)
      subnets   - Subnet configuration and content filters
      wan       - WAN configuration (multi-static-IP)
      ouicheck  - OUI check for a specific Eero node
      transfer  - Transfer statistics (network or one device)
      usage     - Data usage (closes #46)
      ddns      - Dynamic DNS

    \b
    Examples:
      eero network list              # List all networks
      eero network show              # Show current network
      eero network dns show          # Show DNS settings
      eero network guest enable      # Enable guest network
    """
    ensure_cli_context(ctx)


@network_group.command(name="list")
@output_option
@click.pass_context
def network_list(ctx: click.Context, output: Optional[str]) -> None:
    """List all networks.

    Shows the networks you own followed by the networks you administer
    through eero Multi-Admin. The first network listed is the one picked
    by default when no preferred network is set.
    """
    cli_ctx = apply_options(ctx, output=output)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def get_networks(client: EeroClient) -> None:
            with cli_ctx.status("Getting networks..."):
                raw_response = await client.get_networks()

            # Extract networks from raw response
            networks = extract_networks(raw_response)

            # Other formats render the empty result below.
            if not networks and cli_ctx.output_format == OutputFormat.TABLE:
                console.print("[yellow]No networks found[/yellow]")
                return

            # Fetch detailed info for each network (list endpoint returns minimal data)
            detailed_networks = []
            for net in networks:
                net_id = net.get("id") or extract_id_from_url(net.get("url"))
                if net_id:
                    try:
                        with cli_ctx.status(f"Getting details for network {net_id}..."):
                            detail_response = await client.get_network(net_id)
                        detailed_net = extract_network(detail_response)
                        detailed_networks.append(detailed_net)
                    except EeroException:
                        # Fall back to minimal data if detail fetch fails (the SDK
                        # maps every transport failure to an EeroException;
                        # extract_network cannot raise on the dict envelope it returns)
                        detailed_networks.append(net)
                else:
                    detailed_networks.append(net)

            normalized = [normalize_network(n) for n in detailed_networks]

            if cli_ctx.is_structured_output():
                data = [
                    {
                        "id": n.get("id"),
                        "name": n.get("name"),
                        "status": n.get("status"),
                        "public_ip": n.get("public_ip"),
                        "isp_name": n.get("isp_name"),
                    }
                    for n in normalized
                ]
                cli_ctx.render_structured(data, "eero.network.list/v1")
            elif cli_ctx.output_format == OutputFormat.LIST:
                for n in normalized:
                    status = n.get("status", "unknown")
                    print(
                        f"{n.get('id', '') or '':<12}  {n.get('name', '') or '':<25}  "
                        f"{status:<15}  {n.get('public_ip') or 'N/A':<15}  "
                        f"{n.get('isp_name') or 'N/A'}"
                    )
            else:
                table = Table(title="Eero Networks")
                table.add_column("ID", style="dim")
                table.add_column("Name", style="cyan")
                table.add_column("Status", style="green")
                table.add_column("Public IP", style="blue")
                table.add_column("ISP", style="magenta")

                for n in escape_data(normalized):
                    status = n.get("status", "unknown")
                    if "online" in status.lower() or "connected" in status.lower():
                        status_display = f"[green]{status}[/green]"
                    elif "offline" in status.lower():
                        status_display = f"[red]{status}[/red]"
                    else:
                        status_display = f"[yellow]{status}[/yellow]"

                    table.add_row(
                        n.get("id") or "",
                        n.get("name") or "",
                        status_display,
                        n.get("public_ip") or "N/A",
                        n.get("isp_name") or "N/A",
                    )

                console.print(table)

        await run_with_client(get_networks)

    asyncio.run(run_cmd())


@network_group.command(name="use")
@click.argument("network_id")
@click.pass_context
def network_use(ctx: click.Context, network_id: str) -> None:
    """Set preferred network for future commands.

    \b
    Arguments:
      NETWORK_ID  The network ID to use

    \b
    Examples:
      eero network use abc123
    """
    cli_ctx = get_cli_context(ctx)
    console = cli_ctx.console

    # The SDK treats an empty ID as "use the current network", which would
    # "verify" a different network than the one being saved.
    if not network_id.strip():
        cli_ctx.renderer.render_error("NETWORK_ID must not be empty")
        sys.exit(ExitCode.USAGE_ERROR)

    async def run_cmd() -> None:
        async def set_preferred(client: EeroClient) -> None:
            # Verify before saving: any failure must leave the old preference.
            # SDK errors propagate to run_with_client for their exit codes.
            try:
                with cli_ctx.status(f"Verifying network {network_id}..."):
                    raw_response = await client.get_network(network_id)
                net = normalize_network(extract_network(raw_response))
            except AttributeError as e:
                # extract_network/normalize_network raise it (and only it) when
                # `data`, or a field they read, is not the JSON type the API
                # documents (e.g. a string where an object belongs).
                cli_ctx.renderer.render_error(f"Could not verify network {network_id}: {e}")
                sys.exit(ExitCode.GENERIC_ERROR)
            if not net:
                # normalize_network returns {} for an empty `data`.
                cli_ctx.renderer.render_error(
                    f"Could not verify network {network_id}: the API returned no data"
                )
                sys.exit(ExitCode.GENERIC_ERROR)

            client.set_preferred_network(network_id)
            set_preferred_network(network_id)
            console.print(
                f"[bold green]Preferred network set to '{net.get('name')}' "
                f"({network_id})[/bold green]"
            )

        await run_with_client(set_preferred)

    asyncio.run(run_cmd())


@network_group.command(name="show")
@output_option
@network_option
@click.pass_context
def network_show(ctx: click.Context, output: Optional[str], network_id: Optional[str]) -> None:
    """Show current network details.

    Displays comprehensive information about the current network
    including settings, DHCP, and recent speed test results.
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)

    async def run_cmd() -> None:
        async def get_network(client: EeroClient) -> None:
            with cli_ctx.status("Getting network details..."):
                raw_response = await client.get_network(cli_ctx.network_id)

            network = normalize_network(extract_network(raw_response))

            if cli_ctx.is_structured_output():
                # Remove _raw for structured output
                output_data = mask_secrets({k: v for k, v in network.items() if k != "_raw"})
                cli_ctx.render_structured(output_data, "eero.network.show/v1")
            elif cli_ctx.is_list_output():
                # Curated key-value output matching table fields
                from ...formatting.network import get_network_list_data

                list_data = get_network_list_data(network)
                for key, value in list_data.items():
                    print(f"{key}: {value if value is not None else '-'}")
            else:
                from ...formatting import print_network_details

                detail: Literal["brief", "full"] = (
                    "full" if cli_ctx.detail_level == "full" else "brief"
                )
                print_network_details(network, detail_level=detail)

        await run_with_client(get_network)

    asyncio.run(run_cmd())


@network_group.command(name="rename")
@click.option("--name", required=True, help="New network name (SSID)")
@force_option
@network_option
@click.pass_context
def network_rename(
    ctx: click.Context, name: str, force: Optional[bool], network_id: Optional[str]
) -> None:
    """Rename the network (change SSID).

    Note: May require network restart to take effect.

    \b
    Options:
      --name TEXT  New network name (required)

    \b
    Examples:
      eero network rename --name "My Home WiFi"
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.console
    spec = get_write_spec("network rename")
    cli_ctx.active_write_spec = spec

    try:
        require_write_confirmation(
            spec,
            target=f"to '{name}'",
            ctx=SafetyContext(
                force=cli_ctx.force,
                non_interactive=cli_ctx.non_interactive,
                dry_run=cli_ctx.dry_run,
            ),
        )
    except SafetyError as e:
        cli_ctx.renderer.render_error(e.message)
        sys.exit(e.exit_code)

    async def run_cmd() -> None:
        async def set_name(client: EeroClient) -> None:
            with cli_ctx.status(f"Renaming network to '{name}'..."):
                result = await client.set_network_name(name, cli_ctx.network_id)

            if write_accepted(result):
                console.print(f"[bold green]Network renamed to '{name}'[/bold green]")
                console.print("[dim]Note: Network restart may be required[/dim]")
            else:
                console.print("[bold red]Failed to rename network[/bold red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(set_name)

    asyncio.run(run_cmd())


@network_group.command(name="premium")
@output_option
@network_option
@click.pass_context
def network_premium(ctx: click.Context, output: Optional[str], network_id: Optional[str]) -> None:
    """Check Eero Plus subscription status.

    Shows whether Eero Plus/Secure is active and which
    features are available.
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def check_premium(client: EeroClient) -> None:
            with cli_ctx.status("Checking premium status..."):
                raw_response = await client.get_premium_status(cli_ctx.network_id)

            # Extract premium data from raw response
            premium_data = raw_response.get("data", {}) if isinstance(raw_response, dict) else {}

            # Determine if premium is active
            is_premium = premium_data.get("active", False) or premium_data.get("is_active", False)
            if not is_premium:
                # Check for subscription info
                subscription = premium_data.get("subscription", {})
                is_premium = subscription.get("status") == "active"

            if cli_ctx.is_structured_output():
                # The API returns the full network record here, so `text` is
                # redacted like the generic renderer's (formatting/generic.py).
                payload = mask_secrets({**premium_data, "is_active": is_premium})
                if cli_ctx.is_text_output():
                    payload = redact_sensitive(payload)
                cli_ctx.render_structured(payload, "eero.network.premium/v1")
            else:
                status_style = "green" if is_premium else "yellow"
                status_text = "Active" if is_premium else "Not Active"

                content = f"[bold]Eero Plus:[/bold] [{status_style}]{status_text}[/{status_style}]"
                if "plan" in premium_data:
                    content += f"\n[bold]Plan:[/bold] {escape_data(str(premium_data['plan']))}"
                if "expires_at" in premium_data:
                    content += (
                        f"\n[bold]Expires:[/bold] {escape_data(str(premium_data['expires_at']))}"
                    )

                console.print(
                    Panel(
                        content,
                        title="Premium Status",
                        border_style="blue" if is_premium else "yellow",
                    )
                )

        await run_with_client(check_premium)

    asyncio.run(run_cmd())


@network_group.group(name="password")
@click.pass_context
def password_group(ctx: click.Context) -> None:
    """Manage the network's password.

    \b
    Commands:
      set   - Set the network password
      clear - Clear the network password
    """
    pass


@password_group.command(name="set")
@click.option("--password", help="New network password. Omitted, you are prompted (input hidden).")
@force_option
@network_option
@click.pass_context
def password_set(
    ctx: click.Context,
    password: Optional[str],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Set the network's password.

    Disconnects every client while the change propagates.

    \b
    Options:
      --password TEXT  New network password. Omitted, prompts for it
                        (input hidden, confirmed) instead.
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    # --non-interactive without --password can never be satisfied (no prompt
    # will run), so this guard stays first, before any confirmation.
    if password is None and cli_ctx.non_interactive:
        console.print("[red]--password is required when --non-interactive is set[/red]")
        sys.exit(ExitCode.USAGE_ERROR)

    reject_masked_password(console, password)

    spec = get_write_spec("network password set")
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

    # Only ask for the password once the write is actually going to happen.
    if password is None:
        password = click.prompt(
            "Network password",
            hide_input=True,
            confirmation_prompt=True,
            err=True,
        )
        reject_masked_password(console, password)

    async def run_cmd() -> None:
        async def set_password(client: EeroClient) -> None:
            with cli_ctx.status("Setting network password..."):
                result = await client.set_network_password(password, cli_ctx.network_id)

            if write_accepted(result):
                console.print("[bold green]Network password set.[/bold green]")
            else:
                console.print("[red]Failed to set network password[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(set_password)

    asyncio.run(run_cmd())


@password_group.command(name="clear")
@force_option
@network_option
@click.pass_context
def password_clear(ctx: click.Context, force: Optional[bool], network_id: Optional[str]) -> None:
    """Clear the network's password.

    Disconnects every client while the change propagates.
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    spec = get_write_spec("network password clear")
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

    async def run_cmd() -> None:
        async def clear_password(client: EeroClient) -> None:
            with cli_ctx.status("Clearing network password..."):
                result = await client.clear_network_password(cli_ctx.network_id)

            if write_accepted(result):
                console.print("[bold green]Network password cleared.[/bold green]")
            else:
                console.print("[red]Failed to clear network password[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(clear_password)

    asyncio.run(run_cmd())


@network_group.command(name="reboot")
@force_option
@network_option
@click.pass_context
def network_reboot(ctx: click.Context, force: Optional[bool], network_id: Optional[str]) -> None:
    """Reboot every eero on the network.

    Takes Wi-Fi and internet down network-wide while the mesh restarts.
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    spec = get_write_spec("network reboot")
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

    async def run_cmd() -> None:
        async def do_reboot(client: EeroClient) -> None:
            # No read-first: a reboot has no idempotent state to compare
            # against (migration plan §4 phase C row 39).
            with cli_ctx.status("Rebooting network..."):
                result = await client.reboot_network(cli_ctx.network_id)

            if write_accepted(result):
                console.print("[bold green]Network reboot initiated.[/bold green]")
            else:
                console.print("[red]Failed to reboot network[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(do_reboot)

    asyncio.run(run_cmd())


# Import and register subcommand groups after network_group is defined
from .advanced import routing_show, support_group, thread_cmd_group  # noqa: E402
from .backup import backup_group  # noqa: E402
from .ddns import ddns_group  # noqa: E402
from .dhcp import dhcp_group  # noqa: E402
from .dns import dns_group  # noqa: E402
from .entitlements import entitlements_group  # noqa: E402
from .events import network_channels, network_events, network_scan  # noqa: E402
from .forwards import forwards_group  # noqa: E402
from .guest import guest_group  # noqa: E402
from .members import members_group  # noqa: E402
from .notifications import notifications_group  # noqa: E402
from .ouicheck import network_ouicheck  # noqa: E402
from .permissions import network_permissions  # noqa: E402
from .power_saving import power_saving_group  # noqa: E402
from .security import security_group  # noqa: E402
from .speedtest import speedtest_group  # noqa: E402
from .sqm import sqm_group  # noqa: E402
from .subnets import subnets_group  # noqa: E402
from .transfer import network_transfer  # noqa: E402
from .usage import usage_group  # noqa: E402
from .wan import wan_group  # noqa: E402
from .wpa3 import wpa3_per_band_group  # noqa: E402

# Register all subcommand groups
network_group.add_command(dns_group)
network_group.add_command(security_group)
network_group.add_command(sqm_group)
network_group.add_command(guest_group)
network_group.add_command(backup_group)
network_group.add_command(speedtest_group)
network_group.add_command(forwards_group)
network_group.add_command(dhcp_group)
network_group.add_command(ddns_group)
network_group.add_command(routing_show)
network_group.add_command(thread_cmd_group)
network_group.add_command(support_group)
network_group.add_command(entitlements_group)
network_group.add_command(network_events)
network_group.add_command(network_scan)
network_group.add_command(network_channels)
network_group.add_command(network_permissions)
network_group.add_command(notifications_group)
network_group.add_command(members_group)
network_group.add_command(wpa3_per_band_group)
network_group.add_command(power_saving_group)
network_group.add_command(subnets_group)
network_group.add_command(wan_group)
network_group.add_command(network_ouicheck)
network_group.add_command(network_transfer)
network_group.add_command(usage_group)
