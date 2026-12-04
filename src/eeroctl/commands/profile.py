"""Profile commands for the Eero CLI.

Commands:
- eero profile list: List all profiles
- eero profile show: Show profile details
- eero profile create: Create a new profile
- eero profile rename: Rename a profile
- eero profile delete: Delete a profile
- eero profile pause: Pause a profile
- eero profile unpause: Unpause a profile
- eero profile apps: App blocking management
- eero profile schedule: Schedule management
- eero profile dns: Per-profile domain policy and content filters (Eero Plus)
"""

import asyncio
import logging
import sys
from typing import Any, Dict, List, Literal, Optional, Set, Tuple, Union

import click
from eero import EeroClient
from eero.api.dns_policies import PROFILE_CONTENT_FILTER_FLAGS
from eero.api.schedule import ALL_DAYS as SCHEDULE_ALL_DAYS
from eero.exceptions import EeroException, EeroNotFoundException, EeroPremiumRequiredException
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..context import EeroCliContext, ensure_cli_context
from ..days import DAY_ALIASES, canonical_days
from ..exit_codes import ExitCode
from ..options import apply_options, force_option, network_option, output_option
from ..output import OutputFormat
from ..safety import (
    SafetyContext,
    SafetyError,
    WriteSpec,
    get_write_spec,
    require_write_confirmation,
)
from ..transformers import (
    extract_data,
    extract_devices,
    extract_id_from_url,
    extract_profiles,
    normalize_profile,
)
from ..utils import looks_like_sdk_reference, progressive, run_with_client, write_if_changed
from .device import _find_device

_LOGGER = logging.getLogger(__name__)


def _find_profile(profiles: list, identifier: str) -> Optional[Dict[str, Any]]:
    """Find a profile by ID or name (case-insensitive for names)."""
    identifier_lower = identifier.lower()

    for p in profiles:
        prof = normalize_profile(p)

        # Exact match for ID
        if prof.get("id") == identifier:
            return prof

        # Case-insensitive match for name
        name = prof.get("name") or ""
        if name.lower() == identifier_lower:
            return prof

    return None


# Day names: see `eeroctl.days`. `ALL_DAYS` -- the scope `enable_bedtime` uses
# when `days` is omitted -- is capitalised, like every name the CLI sends.

#: The name `enable_bedtime` gives the schedule it creates.
_BEDTIME_NAME = "Bedtime"


def _parse_days(value: Optional[str]) -> Optional[List[str]]:
    """Parse a ``--days`` value into capitalised day names.

    Args:
        value: Comma-separated day names or three-letter abbreviations in
            any case (``"mon,TUE,Wednesday"``), or None when not given.

    Returns:
        The canonical names (``["Monday", "Tuesday", "Wednesday"]``) in the
        order given, without duplicates, or None when *value* is None.

    Raises:
        click.BadParameter: On an unknown day or an empty list.
    """
    if value is None:
        return None
    days = canonical_days(value.split(","), "--days")
    if not days:
        raise click.BadParameter("must name at least one day", param_hint="--days")
    return days


def _days_callback(ctx: click.Context, param: click.Parameter, value: Optional[str]) -> Any:
    """Click callback wrapper around `_parse_days`."""
    return _parse_days(value)


def _day_key(days: Any) -> Tuple[str, ...]:
    """Return a comparable form of a day list: case-, order- and duplicate-insensitive."""
    if not isinstance(days, (list, tuple)):
        return ()
    canonical = {DAY_ALIASES.get(day.strip().lower(), day) for day in days if isinstance(day, str)}
    order = {day: index for index, day in enumerate(SCHEDULE_ALL_DAYS)}
    return tuple(sorted(canonical, key=lambda day: (order.get(day, len(order)), day)))


async def _read_schedules(
    client: EeroClient, cli_ctx: EeroCliContext, profile_id: str
) -> List[Dict[str, Any]]:
    """Read a profile's scheduled pauses as a list of dicts.

    `get_schedules` derives this from the profile's ``schedule`` array since
    eero-api 8.4.4; each element carries ``url``, ``name``, ``enabled``,
    ``days``, ``start`` and ``end`` (no ``id``).
    """
    raw = await client.get_schedules(profile_id, cli_ctx.network_id)
    data = extract_data(raw) if isinstance(raw, dict) else raw
    if not isinstance(data, list):
        return []
    return [entry for entry in data if isinstance(entry, dict)]


def _find_schedule(schedules: List[Dict[str, Any]], schedule_id: str) -> Optional[Dict[str, Any]]:
    """Find a schedule by its ``id`` field or the last segment of its ``url``."""
    for entry in schedules:
        if entry.get("id") == schedule_id or extract_id_from_url(entry.get("url")) == schedule_id:
            return entry
    return None


def _schedule_url(entry: Optional[Dict[str, Any]]) -> Optional[str]:
    """Return a schedule element's own URL, or None if it does not carry one.

    `update_schedule` and `delete_schedule` are only ever given this URL --
    never a profile envelope (which `create_schedule` returns, and which the
    SDK refuses since 8.4.4) and never a bare id.
    """
    url = entry.get("url") if isinstance(entry, dict) else None
    return url if isinstance(url, str) and "/schedules/" in url else None


_UNRECOGNISED_APPLICATIONS_SHAPE = (
    "Unrecognised application list shape from the API; refusing to rewrite the blocked list"
)


def _extract_dns_policy_applications(raw: Any) -> List[Union[str, Dict[str, Any]]]:
    """Extract the ``applications`` list from a `get_dns_policy_applications` envelope.

    Shape (`eero-api` 8.0.1, `DnsPoliciesAPI.get_profile_applications`):
    ``{"meta": {...}, "data": {"applications": [...], "categories_list": [...]}}``.

    Fails closed: `set_profile_blocked_applications` REPLACES the full blocked
    list, so guessing wrong here can silently unblock (or re-block) every
    other application. Raises `EeroException` -- rather than defaulting to an
    empty list -- when `data.applications` is missing or not a list, so a
    caller never proceeds to a write with a guessed-empty starting point.
    """
    data = extract_data(raw) if isinstance(raw, dict) else raw
    if not isinstance(data, dict) or "applications" not in data:
        raise EeroException(_UNRECOGNISED_APPLICATIONS_SHAPE)
    applications = data["applications"]
    if not isinstance(applications, list):
        raise EeroException(_UNRECOGNISED_APPLICATIONS_SHAPE)
    return applications


def _blocked_app_ids(applications: List[Union[str, Dict[str, Any]]]) -> Set[str]:
    """Return the set of currently-blocked application identifiers.

    Each entry is either a bare app id/name (string, treated as already
    blocked -- mirrors the v7 `blocked_apps` list shape) or a dict carrying
    an `"id"`/`"name"` and a boolean `"blocked"` flag.

    Fails closed: raises `EeroException` if any entry matches neither shape,
    or if the list contains dict entries but none of them carry a `"blocked"`
    key at all -- an all-dict, no-`blocked`-key list would otherwise silently
    look like "nothing is blocked" and a block/unblock write would replace
    the real list with a wrong guess.
    """
    blocked: Set[str] = set()
    dict_entries = 0
    entries_with_blocked_key = 0
    for entry in applications:
        if isinstance(entry, str):
            blocked.add(entry)
        elif isinstance(entry, dict) and (
            entry.get("id") is not None or entry.get("name") is not None
        ):
            dict_entries += 1
            if isinstance(entry.get("blocked"), bool):
                entries_with_blocked_key += 1
                if entry["blocked"]:
                    app_id = entry.get("id") or entry.get("name")
                    blocked.add(str(app_id))
        else:
            raise EeroException(_UNRECOGNISED_APPLICATIONS_SHAPE)

    if dict_entries and not entries_with_blocked_key:
        raise EeroException(_UNRECOGNISED_APPLICATIONS_SHAPE)

    return blocked


def _resolve_device_urls(
    all_devices: List[Dict[str, Any]], identifiers: tuple
) -> tuple[list[str], list[str]]:
    """Map device identifiers to URLs; return (resolved_urls, missing_identifiers)."""
    resolved_urls: list[str] = []
    missing: list[str] = []
    for identifier in identifiers:
        found = _find_device(all_devices, identifier)
        if not found or not found.get("url"):
            missing.append(identifier)
        else:
            resolved_urls.append(found["url"])
    return resolved_urls, missing


def _current_profile_device_urls(raw: Any) -> frozenset[str]:
    """Project a raw get_profile_devices response to the set of device URLs."""
    data = extract_data(raw) if isinstance(raw, dict) else raw
    if isinstance(data, dict):
        current_list = data.get("devices", [])
    elif isinstance(data, list):
        current_list = data
    else:
        current_list = []

    current_urls: set[str] = set()
    for entry in current_list or []:
        if isinstance(entry, dict) and entry.get("url"):
            current_urls.add(entry["url"])
        elif isinstance(entry, str):
            current_urls.add(entry)
    return frozenset(current_urls)


@click.group(name="profile")
@click.pass_context
def profile_group(ctx: click.Context) -> None:
    """Manage profiles and parental controls.

    \b
    Commands:
      list     - List all profiles
      show     - Show profile details
      create   - Create a new profile
      rename   - Rename a profile
      delete   - Delete a profile
      pause    - Pause internet access
      unpause  - Resume internet access
      apps     - Blocked apps management
      schedule - Schedule management
      devices  - Device assignment management
      dns      - Per-profile DNS domain policy and content filters (Eero Plus)

    \b
    Examples:
      eero profile list
      eero profile show "Kids"
      eero profile create Kids
      eero profile rename Kids Schoolkids
      eero profile delete Kids --force
      eero profile pause "Kids" --duration 30m
      eero profile apps block "Kids" tiktok
    """
    ensure_cli_context(ctx)


@profile_group.command(name="list")
@output_option
@network_option
@click.pass_context
def profile_list(ctx: click.Context, output: Optional[str], network_id: Optional[str]) -> None:
    """List all profiles."""
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def get_profiles(client: EeroClient) -> None:
            with cli_ctx.status("Getting profiles..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            normalized = [normalize_profile(p) for p in profiles]

            if not normalized:
                console.print("[yellow]No profiles found[/yellow]")
                return

            if cli_ctx.is_structured_output():
                cli_ctx.render_structured(normalized, "eero.profile.list/v1")
            elif cli_ctx.output_format == OutputFormat.LIST:
                for p in normalized:
                    status = "paused" if p.get("paused") else "active"
                    schedule = "enabled" if p.get("schedule_enabled") else "-"
                    default = "yes" if p.get("default") else "-"
                    premium = "yes" if p.get("premium_enabled") else "-"
                    device_count = p.get("device_count", 0)
                    print(
                        f"{p.get('id') or '':<14}  {p.get('name') or '':<20}  {status:<8}  "
                        f"{schedule:<10}  {default:<8}  {premium:<8}  {device_count}"
                    )
            else:
                table = Table(title="Profiles")
                table.add_column("ID", style="dim")
                table.add_column("Name", style="cyan")
                table.add_column("Status")
                table.add_column("Schedule")
                table.add_column("Default")
                table.add_column("Premium")
                table.add_column("Devices", justify="right")

                for p in normalized:
                    if p.get("paused"):
                        status = "[red]Paused[/red]"
                    else:
                        status = "[green]Active[/green]"
                    schedule = (
                        "[blue]Enabled[/blue]" if p.get("schedule_enabled") else "[dim]-[/dim]"
                    )
                    default = "[yellow]★[/yellow]" if p.get("default") else "[dim]-[/dim]"
                    premium = "[magenta]✓[/magenta]" if p.get("premium_enabled") else "[dim]-[/dim]"
                    device_count = p.get("device_count", 0)

                    table.add_row(
                        p.get("id") or "",
                        p.get("name") or "",
                        status,
                        schedule,
                        default,
                        premium,
                        str(device_count),
                    )

                console.print(table)

        await run_with_client(get_profiles)

    asyncio.run(run_cmd())


@profile_group.command(name="show")
@click.argument("profile_identifier")
@output_option
@network_option
@click.pass_context
def profile_show(
    ctx: click.Context, profile_identifier: str, output: Optional[str], network_id: Optional[str]
) -> None:
    """Show details of a specific profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def get_profile(client: EeroClient) -> None:
            # A path/URL/hostile-shaped identifier goes straight to the
            # id-validated SDK method, verbatim -- never pre-validated here
            # (migration plan §2.5 decision 2). `EeroValidationException` is
            # deliberately not caught: it propagates to `run_with_client` and
            # maps to exit 2. Only a well-shaped-but-absent id/path/URL
            # (`EeroNotFoundException`, or an empty envelope) falls through
            # to "not found"; plain names skip straight to the existing
            # list-and-match resolution below.
            profile: Optional[Dict[str, Any]] = None
            if looks_like_sdk_reference(profile_identifier):
                with cli_ctx.status("Getting profile details..."):
                    try:
                        raw_detail = await client.get_profile(
                            profile_identifier, cli_ctx.network_id
                        )
                    except EeroNotFoundException:
                        raw_detail = None

                data = extract_data(raw_detail) if isinstance(raw_detail, dict) else None
                if isinstance(data, dict) and data:
                    profile = normalize_profile(data)

                if profile is None:
                    console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                    console.print("[dim]Try: eero profile list[/dim]")
                    sys.exit(ExitCode.NOT_FOUND)
            else:
                with cli_ctx.status("Finding profile..."):
                    raw_response = await client.get_profiles(cli_ctx.network_id)

                profiles = extract_profiles(raw_response)
                target = _find_profile(profiles, profile_identifier)

                if not target or not target.get("id"):
                    console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                    console.print("[dim]Try: eero profile list[/dim]")
                    sys.exit(ExitCode.NOT_FOUND)

                with cli_ctx.status("Getting profile details..."):
                    raw_detail = await client.get_profile(target["id"], cli_ctx.network_id)

                profile = normalize_profile(extract_data(raw_detail))

            if cli_ctx.is_structured_output():
                cli_ctx.render_structured(profile, "eero.profile.show/v1")
            elif cli_ctx.is_list_output():
                # Curated key-value output matching table fields
                from ..formatting.profile import get_profile_list_data

                list_data = get_profile_list_data(profile)
                for key, value in list_data.items():
                    print(f"{key}: {value if value is not None else '-'}")
            else:
                from ..formatting import print_profile_details

                detail: Literal["brief", "full"] = (
                    "full" if cli_ctx.detail_level == "full" else "brief"
                )
                print_profile_details(profile, detail_level=detail)

        await run_with_client(get_profile)

    asyncio.run(run_cmd())


@profile_group.command(name="create")
@click.argument("name")
@output_option
@network_option
@click.pass_context
def profile_create(
    ctx: click.Context, name: str, output: Optional[str], network_id: Optional[str]
) -> None:
    """Create a new profile.

    \b
    Arguments:
      NAME  Name for the new profile
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console
    spec = get_write_spec("profile create")
    cli_ctx.active_write_spec = spec

    try:
        require_write_confirmation(
            spec,
            target=name,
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
        async def create_profile(client: EeroClient) -> None:
            with cli_ctx.status("Creating profile..."):
                result = await client.create_profile(name, network_id=cli_ctx.network_id)

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200:
                profile = normalize_profile(extract_data(result))

                if cli_ctx.is_structured_output():
                    cli_ctx.render_structured(profile, "eero.profile.create/v1")
                elif cli_ctx.is_list_output():
                    from ..formatting.profile import get_profile_list_data

                    list_data = get_profile_list_data(profile)
                    for key, value in list_data.items():
                        print(f"{key}: {value if value is not None else '-'}")
                else:
                    console.print(
                        f"[bold green]Profile created:[/bold green] "
                        f"{profile.get('name') or name} ({profile.get('id') or ''})"
                    )
            else:
                console.print("[red]Failed to create profile[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(create_profile)

    asyncio.run(run_cmd())


@profile_group.command(name="rename")
@click.argument("profile_identifier")
@click.argument("new_name")
@force_option
@network_option
@click.pass_context
def profile_rename(
    ctx: click.Context,
    profile_identifier: str,
    new_name: str,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Rename a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      NEW_NAME            New name for the profile
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def rename_profile(client: EeroClient) -> None:
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile rename")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=f"{target.get('name') or profile_identifier} → {new_name}",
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

            with cli_ctx.status("Renaming profile..."):
                result = await client.rename_profile(target["id"], new_name, cli_ctx.network_id)

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200 or result:
                console.print(f"[bold green]Profile renamed to '{new_name}'[/bold green]")
            else:
                console.print("[red]Failed to rename profile[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(rename_profile)

    asyncio.run(run_cmd())


@profile_group.command(name="delete")
@click.argument("profile_identifier")
@force_option
@network_option
@click.pass_context
def profile_delete(
    ctx: click.Context,
    profile_identifier: str,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Delete a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def delete_profile(client: EeroClient) -> None:
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile delete")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=target.get("name") or profile_identifier,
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

            with cli_ctx.status("Deleting profile..."):
                result = await client.delete_profile(target["id"], cli_ctx.network_id)

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200 or result:
                console.print("[bold green]Profile deleted[/bold green]")
            else:
                console.print("[red]Failed to delete profile[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(delete_profile)

    asyncio.run(run_cmd())


@profile_group.command(name="pause")
@click.argument("profile_identifier")
@click.option("--duration", "-d", help="Duration (e.g., 30m, 1h)")
@force_option
@network_option
@click.pass_context
def profile_pause(
    ctx: click.Context,
    profile_identifier: str,
    duration: Optional[str],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Pause internet access for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name

    \b
    Options:
      --duration, -d  Duration (e.g., 30m, 1h)
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    _set_profile_paused(cli_ctx, profile_identifier, True)


@profile_group.command(name="unpause")
@click.argument("profile_identifier")
@force_option
@network_option
@click.pass_context
def profile_unpause(
    ctx: click.Context, profile_identifier: str, force: Optional[bool], network_id: Optional[str]
) -> None:
    """Resume internet access for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    _set_profile_paused(cli_ctx, profile_identifier, False)


def _set_profile_paused(cli_ctx: EeroCliContext, profile_identifier: str, paused: bool) -> None:
    """Pause or unpause a profile."""
    console = cli_ctx.console
    action = "pause" if paused else "unpause"
    spec = get_write_spec(f"profile {action}")
    cli_ctx.active_write_spec = spec

    async def run_cmd() -> None:
        async def toggle_pause(client: EeroClient) -> None:
            # Find profile first
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            try:
                require_write_confirmation(
                    spec,
                    target=target.get("name") or profile_identifier,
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

            # Already fetched above (target["paused"]), so no extra read
            # round-trip is needed for the skip-unchanged check.
            async def read() -> bool:
                return bool(target.get("paused", not paused))

            async def write() -> Any:
                with cli_ctx.status(f"{progressive(action)} profile..."):
                    return await client.pause_profile(target["id"], paused, cli_ctx.network_id)

            await write_if_changed(
                read,
                paused,
                write,
                force=cli_ctx.force,
                console=cli_ctx.err_console,
                read_command=spec.read_command,
            )

        await run_with_client(toggle_pause)

    asyncio.run(run_cmd())


# ==================== Apps Subcommand Group ====================


@profile_group.group(name="apps")
@click.pass_context
def apps_group(ctx: click.Context) -> None:
    """Manage blocked applications (Eero Plus).

    \b
    Commands:
      list    - List blocked apps
      block   - Block app(s)
      unblock - Unblock app(s)
    """
    pass


@apps_group.command(name="list")
@click.argument("profile_identifier")
@output_option
@network_option
@click.pass_context
def apps_list(
    ctx: click.Context, profile_identifier: str, output: Optional[str], network_id: Optional[str]
) -> None:
    """List blocked applications for a profile."""
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console
    renderer = cli_ctx.renderer

    async def run_cmd() -> None:
        async def get_apps(client: EeroClient) -> None:
            # Find profile first
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            with cli_ctx.status("Getting blocked apps..."):
                try:
                    raw_apps = await client.get_dns_policy_applications(
                        target["id"], cli_ctx.network_id
                    )
                except EeroException as e:
                    if isinstance(e, EeroPremiumRequiredException):
                        cli_ctx.err_console.print(
                            "[yellow]This feature requires Eero Plus[/yellow]"
                        )
                        sys.exit(ExitCode.PREMIUM_REQUIRED)
                    raise

            applications = _extract_dns_policy_applications(raw_apps)
            apps = sorted(_blocked_app_ids(applications))

            apps_data = {"profile": target.get("name"), "blocked_apps": apps}

            if cli_ctx.is_json_output():
                renderer.render_json(apps_data, "eero.profile.apps.list/v1")
            elif cli_ctx.is_list_output():
                renderer.render_text(apps_data, "eero.profile.apps.list/v1")
            else:
                if not apps:
                    console.print("[dim]No blocked applications[/dim]")
                else:
                    console.print(f"[bold]Blocked Applications ({len(apps)}):[/bold]")
                    for app in apps:
                        console.print(f"  • {app}")

        await run_with_client(get_apps)

    asyncio.run(run_cmd())


async def _require_profile(
    client: EeroClient, cli_ctx: EeroCliContext, profile_identifier: str, console: Console
) -> Dict[str, Any]:
    """Resolve PROFILE_IDENTIFIER to a profile with an id, or exit NOT_FOUND."""
    with cli_ctx.status("Finding profile..."):
        raw_profiles = await client.get_profiles(cli_ctx.network_id)

    target = _find_profile(extract_profiles(raw_profiles), profile_identifier)
    if not target or not target.get("id"):
        console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
        console.print("[dim]Try: eero profile list[/dim]")
        sys.exit(ExitCode.NOT_FOUND)
    return target


async def _update_blocked_apps(
    client: EeroClient,
    cli_ctx: EeroCliContext,
    spec: WriteSpec,
    profile_identifier: str,
    apps: tuple,
    action: Literal["block", "unblock"],
) -> None:
    """Read-modify-write a profile's blocked application list."""
    console = cli_ctx.console
    target = await _require_profile(client, cli_ctx, profile_identifier, console)

    try:
        require_write_confirmation(
            spec,
            target=f"{target.get('name') or profile_identifier}: {', '.join(apps)}",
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

    with cli_ctx.status("Getting current blocked apps..."):
        try:
            raw_apps = await client.get_dns_policy_applications(target["id"], cli_ctx.network_id)
        except EeroException as e:
            if isinstance(e, EeroPremiumRequiredException):
                cli_ctx.err_console.print("[yellow]This feature requires Eero Plus[/yellow]")
                sys.exit(ExitCode.PREMIUM_REQUIRED)
            raise

    current = _blocked_app_ids(_extract_dns_policy_applications(raw_apps))
    new_blocked = current | set(apps) if action == "block" else current - set(apps)

    # `set_profile_blocked_applications` REPLACES the full list -- show
    # the user exactly what will be sent before issuing the write.
    cli_ctx.err_console.print(f"Blocked applications after this change: {sorted(new_blocked)}")

    result = await _write_blocked_apps(client, cli_ctx, target["id"], sorted(new_blocked), action)

    meta = result.get("meta", {}) if isinstance(result, dict) else {}
    if meta.get("code") == 200 or result:
        for app in apps:
            console.print(f"[green]✓[/green] {app} {action}ed")
    else:
        console.print(f"[red]✗[/red] Failed to {action} apps")
        sys.exit(ExitCode.GENERIC_ERROR)


async def _write_blocked_apps(
    client: EeroClient,
    cli_ctx: EeroCliContext,
    profile_id: str,
    blocked: List[str],
    action: Literal["block", "unblock"],
) -> Any:
    """Send the replacement blocked-application list; exit on API failure."""
    with cli_ctx.status(f"{progressive(action)} apps..."):
        try:
            return await client.set_profile_blocked_applications(
                profile_id, blocked, cli_ctx.network_id
            )
        except EeroException as e:
            if isinstance(e, EeroPremiumRequiredException):
                cli_ctx.err_console.print("[yellow]This feature requires Eero Plus[/yellow]")
                sys.exit(ExitCode.PREMIUM_REQUIRED)
            cli_ctx.console.print(f"[red]✗[/red] Error {action}ing apps: {e}")
            sys.exit(ExitCode.GENERIC_ERROR)


@apps_group.command(name="block")
@click.argument("profile_identifier")
@click.argument("apps", nargs=-1, required=True)
@force_option
@network_option
@click.pass_context
def apps_block(
    ctx: click.Context,
    profile_identifier: str,
    apps: tuple,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Block application(s) for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      APPS                App identifier(s) to block

    \b
    Examples:
      eero profile apps block "Kids" tiktok facebook
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    spec = get_write_spec("profile apps block")
    cli_ctx.active_write_spec = spec

    async def run_cmd() -> None:
        async def block_apps(client: EeroClient) -> None:
            await _update_blocked_apps(client, cli_ctx, spec, profile_identifier, apps, "block")

        await run_with_client(block_apps)

    asyncio.run(run_cmd())


@apps_group.command(name="unblock")
@click.argument("profile_identifier")
@click.argument("apps", nargs=-1, required=True)
@force_option
@network_option
@click.pass_context
def apps_unblock(
    ctx: click.Context,
    profile_identifier: str,
    apps: tuple,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Unblock application(s) for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      APPS                App identifier(s) to unblock
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    spec = get_write_spec("profile apps unblock")
    cli_ctx.active_write_spec = spec

    async def run_cmd() -> None:
        async def unblock_apps(client: EeroClient) -> None:
            await _update_blocked_apps(client, cli_ctx, spec, profile_identifier, apps, "unblock")

        await run_with_client(unblock_apps)

    asyncio.run(run_cmd())


# ==================== Schedule Subcommand Group ====================


@profile_group.group(name="schedule")
@click.pass_context
def schedule_group(ctx: click.Context) -> None:
    """Manage internet access schedule.

    \b
    Commands:
      show   - Show schedule
      set    - Set bedtime schedule
      update - Change one schedule entry
      clear  - Clear all schedules
      delete - Delete one schedule entry
    """
    pass


@schedule_group.command(name="show")
@click.argument("profile_identifier")
@output_option
@network_option
@click.pass_context
def schedule_show(
    ctx: click.Context, profile_identifier: str, output: Optional[str], network_id: Optional[str]
) -> None:
    """Show schedule for a profile."""
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console
    renderer = cli_ctx.renderer

    async def run_cmd() -> None:
        async def get_schedule(client: EeroClient) -> None:
            # Find profile first
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            with cli_ctx.status("Getting schedule..."):
                schedules = await _read_schedules(client, cli_ctx, target["id"])

            if cli_ctx.is_json_output():
                renderer.render_json({"schedules": schedules}, "eero.profile.schedule.show/v1")
            elif cli_ctx.is_list_output():
                renderer.render_text({"schedules": schedules}, "eero.profile.schedule.show/v1")
            else:
                if not schedules:
                    content = "[dim]No schedules set[/dim]"
                else:
                    lines = []
                    for i, pause in enumerate(schedules, 1):
                        name = pause.get("name", "?")
                        days = ", ".join(_day_key(pause.get("days")))
                        start = pause.get("start", "?")
                        end = pause.get("end", "?")
                        enabled = pause.get("enabled", False)
                        status = "[green]enabled[/green]" if enabled else "[dim]disabled[/dim]"
                        schedule_id = extract_id_from_url(pause.get("url")) or "?"
                        lines.append(
                            f"{i}. {name} ({status}) {days}: {start} - {end}  [dim]id {schedule_id}[/dim]"
                        )
                    content = "\n".join(lines)

                console.print(Panel(content, title="Schedule", border_style="blue"))

        await run_with_client(get_schedule)

    asyncio.run(run_cmd())


@schedule_group.command(name="set")
@click.argument("profile_identifier")
@click.option("--start", required=True, help="Start time (HH:MM)")
@click.option("--end", required=True, help="End time (HH:MM)")
@click.option(
    "--days",
    callback=_days_callback,
    help="Days, comma-separated: full names or mon,tue,… in any case (default: every day)",
)
@force_option
@network_option
@click.pass_context
def schedule_set(
    ctx: click.Context,
    profile_identifier: str,
    start: str,
    end: str,
    days: Optional[List[str]],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Set bedtime schedule for a profile.

    Manages the one entry named "Bedtime": creates it when the profile has
    none, changes it in place when its start, end or days differ, and
    makes no change when they already match.

    \b
    Options:
      --start TEXT  Start time (HH:MM, required)
      --end TEXT    End time (HH:MM, required)
      --days TEXT   Days (comma-separated, defaults to all; any case,
                    full names or three-letter abbreviations)

    \b
    Creating the entry is a live-verified write. Changing an existing one
    goes through the SDK's update_schedule, which is not verified against
    a live network and is a non-atomic read-merge-write.

    \b
    Examples:
      eero profile schedule set "Kids" --start 21:00 --end 07:00
      eero profile schedule set "Kids" --start 22:00 --end 06:00 --days mon,tue,wed,thu,fri
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    days_list = days

    async def run_cmd() -> None:
        async def set_schedule(client: EeroClient) -> None:
            # Find profile first
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            # Read before confirming: whether a "Bedtime" entry already
            # exists decides between a create and an in-place update, and the
            # prompt must name the right one.
            with cli_ctx.status("Reading current schedule..."):
                schedules = await _read_schedules(client, cli_ctx, target["id"])
            existing = next((e for e in schedules if e.get("name") == _BEDTIME_NAME), None)
            existing_url = _schedule_url(existing)
            if existing is not None and existing_url is None:
                # Creating would add a second "Bedtime" next to this one.
                console.print(
                    "[red]The existing Bedtime entry has no schedule URL; refusing to "
                    "change it or add a second one[/red]"
                )
                sys.exit(ExitCode.GENERIC_ERROR)

            spec = get_write_spec(
                "profile schedule update" if existing_url else "profile schedule set"
            )
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=f"{target.get('name') or profile_identifier} ({start} - {end})",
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

            wanted_days = list(days_list or SCHEDULE_ALL_DAYS)
            # A bedtime that is set is an active one: a disabled entry with
            # the same times still counts as a change (enable_bedtime always
            # created an enabled entry).
            desired = (start, end, _day_key(wanted_days), True)

            async def read() -> Any:
                if existing is None:
                    # Sentinel: no existing "Bedtime" schedule to compare against.
                    return ("", "", (), False)
                return (
                    existing.get("start"),
                    existing.get("end"),
                    _day_key(existing.get("days")),
                    existing.get("enabled") is not False,
                )

            async def write() -> Any:
                with cli_ctx.status("Setting schedule..."):
                    if existing_url:
                        # Change the existing entry rather than adding a
                        # second "Bedtime" next to it.
                        return await client.update_schedule(
                            existing_url, start=start, end=end, days=wanted_days, enabled=True
                        )
                    return await client.enable_bedtime(
                        target["id"], start, end, days_list, cli_ctx.network_id
                    )

            await write_if_changed(
                read,
                desired,
                write,
                force=cli_ctx.force,
                console=console,
                read_command=spec.read_command,
            )

        await run_with_client(set_schedule)

    asyncio.run(run_cmd())


@schedule_group.command(name="update")
@click.argument("profile_identifier")
@click.argument("schedule_id")
@click.option("--name", help="New name")
@click.option("--start", help="New start time (HH:MM)")
@click.option("--end", help="New end time (HH:MM)")
@click.option(
    "--days",
    callback=_days_callback,
    help="New days, comma-separated: full names or mon,tue,… in any case",
)
@click.option("--enable/--disable", "enabled", default=None, help="Turn the entry on or off")
@force_option
@network_option
@click.pass_context
def schedule_update(
    ctx: click.Context,
    profile_identifier: str,
    schedule_id: str,
    name: Optional[str],
    start: Optional[str],
    end: Optional[str],
    days: Optional[List[str]],
    enabled: Optional[bool],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Change one schedule entry for a profile.

    Only the options given are changed; the rest keep their current values.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      SCHEDULE_ID          Schedule id, or the tail of its `url`
                            (see `eero profile schedule show`)

    \b
    The SDK reads the entry, merges your changes and sends the whole entry
    back, so an edit someone else makes in between is overwritten. Check the
    result with `eero profile schedule show`.

    \b
    Examples:
      eero profile schedule update "Kids" 123456 --start 20:30
      eero profile schedule update "Kids" 123456 --days sat,sun --disable
    """
    changes: Dict[str, Any] = {
        key: value
        for key, value in (
            ("name", name),
            ("start", start),
            ("end", end),
            ("days", days),
            ("enabled", enabled),
        )
        if value is not None
    }
    if not changes:
        raise click.UsageError(
            "Nothing to change: pass at least one of --name, --start, --end, --days, "
            "--enable/--disable."
        )

    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console
    spec = get_write_spec("profile schedule update")
    cli_ctx.active_write_spec = spec

    def comparable(values: Dict[str, Any]) -> Dict[str, Any]:
        return {
            key: _day_key(value) if key == "days" else value
            for key, value in values.items()
            if key in changes
        }

    async def run_cmd() -> None:
        async def update_one(client: EeroClient) -> None:
            target = await _require_profile(client, cli_ctx, profile_identifier, console)

            with cli_ctx.status("Finding schedule..."):
                schedules = await _read_schedules(client, cli_ctx, target["id"])

            match = _find_schedule(schedules, schedule_id)
            if match is None:
                console.print(f"[red]Schedule '{schedule_id}' not found[/red]")
                console.print(f"[dim]Try: eero profile schedule show {profile_identifier}[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            match_url = _schedule_url(match)
            if match_url is None:
                console.print(
                    f"[red]Schedule '{schedule_id}' has no schedule URL; refusing to update[/red]"
                )
                sys.exit(ExitCode.GENERIC_ERROR)

            try:
                require_write_confirmation(
                    spec,
                    target=f"{match.get('name') or schedule_id} "
                    f"({target.get('name') or profile_identifier})",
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

            async def read() -> Any:
                return comparable(match)

            async def write() -> Any:
                with cli_ctx.status("Updating schedule..."):
                    return await client.update_schedule(match_url, **changes)

            await write_if_changed(
                read,
                comparable(changes),
                write,
                force=cli_ctx.force,
                console=console,
                read_command=f"eero profile schedule show {profile_identifier}",
            )

        await run_with_client(update_one)

    asyncio.run(run_cmd())


@schedule_group.command(name="clear")
@click.argument("profile_identifier")
@force_option
@network_option
@click.pass_context
def schedule_clear(
    ctx: click.Context, profile_identifier: str, force: Optional[bool], network_id: Optional[str]
) -> None:
    """Clear all schedules for a profile."""
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.console

    async def run_cmd() -> None:
        async def clear_schedule(client: EeroClient) -> None:
            # Find profile first
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile schedule clear")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=target.get("name") or profile_identifier,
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

            with cli_ctx.status("Clearing schedule..."):
                results = await client.clear_profile_schedule(target["id"], cli_ctx.network_id)

            # `clear_profile_schedule` returns a list of raw responses, one per
            # deleted pause (eero-api 8.0.1); success = every element's
            # `meta.code` is 2xx (an empty list means there was nothing to clear).
            results_list = results if isinstance(results, list) else []
            all_succeeded = all(
                200 <= r.get("meta", {}).get("code", 0) < 300
                for r in results_list
                if isinstance(r, dict)
            )
            if all_succeeded:
                console.print(
                    f"[bold green]Schedule cleared ({len(results_list)} entry(ies))[/bold green]"
                )
            else:
                console.print("[red]Failed to clear schedule[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(clear_schedule)

    asyncio.run(run_cmd())


@schedule_group.command(name="delete")
@click.argument("profile_identifier")
@click.argument("schedule_id")
@force_option
@network_option
@click.pass_context
def schedule_delete(
    ctx: click.Context,
    profile_identifier: str,
    schedule_id: str,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Delete one schedule entry for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      SCHEDULE_ID          Schedule id, or the tail of its `url`
                            (see `eero profile schedule show`)
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    async def run_cmd() -> None:
        async def delete_one(client: EeroClient) -> None:
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            with cli_ctx.status("Finding schedule..."):
                schedules = await _read_schedules(client, cli_ctx, target["id"])

            # `delete_schedule` rejects a bare id and, since eero-api 8.4.4,
            # any envelope that is not a schedule's own (e.g. the profile
            # envelope `create_schedule` returns). Match on the element's
            # `id` when present, else the tail of its `url`, and pass only
            # that element's own schedule URL.
            match = _find_schedule(schedules, schedule_id)

            if match is None:
                console.print(f"[red]Schedule '{schedule_id}' not found[/red]")
                console.print(f"[dim]Try: eero profile schedule show {profile_identifier}[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            match_url = _schedule_url(match)
            if match_url is None:
                console.print(
                    f"[red]Schedule '{schedule_id}' has no schedule URL; refusing to delete[/red]"
                )
                sys.exit(ExitCode.GENERIC_ERROR)

            spec = get_write_spec("profile schedule delete")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=match.get("name") or schedule_id,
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

            with cli_ctx.status("Deleting schedule..."):
                result = await client.delete_schedule(match_url)

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200 or result:
                console.print("[bold green]Schedule deleted[/bold green]")
            else:
                console.print("[red]Failed to delete schedule[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(delete_one)

    asyncio.run(run_cmd())


# ==================== Devices Subcommand Group ====================


@profile_group.group(name="devices")
@click.pass_context
def devices_group(ctx: click.Context) -> None:
    """Manage a profile's assigned devices.

    \b
    Commands:
      set - Set the devices assigned to a profile
    """
    pass


@devices_group.command(name="set")
@click.argument("profile_identifier")
@click.argument("devices", nargs=-1, required=True)
@force_option
@network_option
@click.pass_context
def devices_set(
    ctx: click.Context,
    profile_identifier: str,
    devices: tuple,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Set the devices assigned to a profile.

    REPLACES the full device assignment for the profile with exactly the
    device(s) given here.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      DEVICES              Device id, MAC, or name(s) to assign

    \b
    Examples:
      eero profile devices set "Kids" "iPad" AA:BB:CC:DD:EE:FF
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    async def run_cmd() -> None:
        async def set_devices(client: EeroClient) -> None:
            target = await _require_profile(client, cli_ctx, profile_identifier, console)

            with cli_ctx.status("Finding devices..."):
                raw_devices = await client.get_devices(cli_ctx.network_id)

            all_devices = extract_devices(raw_devices)
            resolved_urls, missing = _resolve_device_urls(all_devices, devices)
            if missing:
                console.print(f"[red]Device(s) not found: {', '.join(missing)}[/red]")
                console.print("[dim]Try: eero device list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile devices set")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=target.get("name") or profile_identifier,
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

            desired = frozenset(resolved_urls)

            async def read() -> frozenset:
                with cli_ctx.status("Reading current profile devices..."):
                    raw_current = await client.get_profile_devices(target["id"], cli_ctx.network_id)
                return _current_profile_device_urls(raw_current)

            async def write() -> Any:
                with cli_ctx.status("Setting profile devices..."):
                    return await client.set_profile_devices(
                        target["id"], resolved_urls, cli_ctx.network_id
                    )

            await write_if_changed(
                read,
                desired,
                write,
                force=cli_ctx.force,
                console=console,
                read_command=spec.read_command,
            )

        await run_with_client(set_devices)

    asyncio.run(run_cmd())


# ==================== DNS Subcommand Group ====================


@profile_group.group(name="dns")
@click.pass_context
def profile_dns_group(ctx: click.Context) -> None:
    """Per-profile DNS domain policy and content filters (Eero Plus).

    \b
    Commands:
      allow   - Allow a domain for a profile
      block   - Block a domain for a profile
      filters - Content-category filters (show / set)
    """
    pass


@profile_dns_group.command(name="allow")
@click.argument("profile_identifier")
@click.argument("domain")
@click.option("--override", is_flag=True, help="Override an existing block for this domain")
@click.option("--delete", "is_delete", is_flag=True, help="Remove domain from the allow list")
@force_option
@network_option
@click.pass_context
def profile_dns_allow(
    ctx: click.Context,
    profile_identifier: str,
    domain: str,
    override: bool,
    is_delete: bool,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Allow a domain for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      DOMAIN               Domain to allow
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    async def run_cmd() -> None:
        async def allow(client: EeroClient) -> None:
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile dns allow")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=f"{domain} for {target.get('name') or profile_identifier}",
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

            with cli_ctx.status(f"Allowing '{domain}'..."):
                try:
                    result = await client.allow_domain_for_profiles(
                        domain,
                        cli_ctx.network_id,
                        profiles=[target["id"]],
                        override=override or None,
                        is_delete=is_delete or None,
                    )
                except EeroException as e:
                    if isinstance(e, EeroPremiumRequiredException):
                        cli_ctx.err_console.print(
                            "[yellow]This feature requires Eero Plus[/yellow]"
                        )
                        sys.exit(ExitCode.PREMIUM_REQUIRED)
                    raise

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200 or result:
                console.print(f"[bold green]'{domain}' allowed[/bold green]")
            else:
                console.print(f"[red]Failed to allow '{domain}'[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(allow)

    asyncio.run(run_cmd())


@profile_dns_group.command(name="block")
@click.argument("profile_identifier")
@click.argument("domain")
@click.option("--override", is_flag=True, help="Override an existing allow for this domain")
@click.option("--delete", "is_delete", is_flag=True, help="Remove domain from the block list")
@force_option
@network_option
@click.pass_context
def profile_dns_block(
    ctx: click.Context,
    profile_identifier: str,
    domain: str,
    override: bool,
    is_delete: bool,
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Block a domain for a profile.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name
      DOMAIN               Domain to block
    """
    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console

    async def run_cmd() -> None:
        async def block(client: EeroClient) -> None:
            with cli_ctx.status("Finding profile..."):
                raw_response = await client.get_profiles(cli_ctx.network_id)

            profiles = extract_profiles(raw_response)
            target = _find_profile(profiles, profile_identifier)

            if not target or not target.get("id"):
                console.print(f"[red]Profile '{profile_identifier}' not found[/red]")
                console.print("[dim]Try: eero profile list[/dim]")
                sys.exit(ExitCode.NOT_FOUND)

            spec = get_write_spec("profile dns block")
            cli_ctx.active_write_spec = spec
            try:
                require_write_confirmation(
                    spec,
                    target=f"{domain} for {target.get('name') or profile_identifier}",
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

            with cli_ctx.status(f"Blocking '{domain}'..."):
                try:
                    result = await client.block_domain_for_profiles(
                        domain,
                        cli_ctx.network_id,
                        profiles=[target["id"]],
                        override=override or None,
                        is_delete=is_delete or None,
                    )
                except EeroException as e:
                    if isinstance(e, EeroPremiumRequiredException):
                        cli_ctx.err_console.print(
                            "[yellow]This feature requires Eero Plus[/yellow]"
                        )
                        sys.exit(ExitCode.PREMIUM_REQUIRED)
                    raise

            meta = result.get("meta", {}) if isinstance(result, dict) else {}
            if meta.get("code") == 200 or result:
                console.print(f"[bold green]'{domain}' blocked[/bold green]")
            else:
                console.print(f"[red]Failed to block '{domain}'[/red]")
                sys.exit(ExitCode.GENERIC_ERROR)

        await run_with_client(block)

    asyncio.run(run_cmd())


# ==================== DNS Content Filters ====================

#: The content-category flags `set_profile_content_filters` accepts, from the
#: SDK's own `PROFILE_CONTENT_FILTER_FLAGS` (eero-api 8.5.0). The API discards
#: unknown keys with a 200, so the CLI validates against this set too.
CONTENT_FILTER_FLAGS: Tuple[str, ...] = tuple(sorted(PROFILE_CONTENT_FILTER_FLAGS))

_CONTENT_FILTER_REQUIREMENT = (
    "Content filters need Eero Plus, and changes apply only while the network's "
    "DNS-policy subsystem is enabled (premium_dns.dns_policies_enabled). "
    "A capability flag (capabilities.<name>.capable) only means the feature is "
    "available, not that it is on."
)


def _unified_content_filters(data: Any) -> Optional[Dict[str, bool]]:
    """Return ``data.unified_content_filters.dns_policies`` as flag -> bool, or None.

    This is where `get_profile_dns_policies` carries the ten flags that
    `set_profile_content_filters` writes (the legacy four under
    ``data.dns_policies`` are a subset). Non-boolean values are dropped.
    """
    unified = data.get("unified_content_filters") if isinstance(data, dict) else None
    flags = unified.get("dns_policies") if isinstance(unified, dict) else None
    if not isinstance(flags, dict):
        return None
    return {key: value for key, value in flags.items() if isinstance(value, bool)}


async def _dns_policies_enabled(client: EeroClient, cli_ctx: EeroCliContext) -> Optional[bool]:
    """Read ``premium_dns.dns_policies_enabled`` from the network, or None if unknown.

    This is the subsystem switch, not ``capabilities.<name>.capable`` (which
    only says the feature is available). Advisory only: a failed read is
    reported as unknown rather than failing the command.
    """
    try:
        raw = await client.get_network(cli_ctx.network_id)
    except EeroException as e:
        _LOGGER.debug("Could not read premium_dns.dns_policies_enabled: %s", e)
        return None
    data = extract_data(raw) if isinstance(raw, dict) else None
    premium_dns = data.get("premium_dns") if isinstance(data, dict) else None
    value = premium_dns.get("dns_policies_enabled") if isinstance(premium_dns, dict) else None
    return value if isinstance(value, bool) else None


def _warn_if_dns_policies_disabled(cli_ctx: EeroCliContext, enabled: Optional[bool]) -> None:
    """Warn on stderr when the DNS-policy subsystem is known to be off."""
    if enabled is False:
        cli_ctx.err_console.print(
            "[yellow]Warning:[/yellow] the DNS-policy subsystem is off on this network "
            "(premium_dns.dns_policies_enabled is false); content filters are not applied, "
            "and the API may accept a change without applying it."
        )


async def _read_profile_dns_policies(
    client: EeroClient, cli_ctx: EeroCliContext, profile_id: str
) -> Any:
    """Read a profile's DNS policies; exit PREMIUM_REQUIRED when the API says so."""
    try:
        raw = await client.get_profile_dns_policies(profile_id, cli_ctx.network_id)
    except EeroPremiumRequiredException:
        cli_ctx.err_console.print("[yellow]This feature requires Eero Plus[/yellow]")
        sys.exit(ExitCode.PREMIUM_REQUIRED)
    return extract_data(raw) if isinstance(raw, dict) else raw


@profile_dns_group.group(name="filters")
@click.pass_context
def profile_dns_filters_group(ctx: click.Context) -> None:
    """Per-profile content-category filters (Eero Plus).

    \b
    Commands:
      show - Show a profile's content filters
      set  - Turn content filters on or off (unverified write)

    \b
    Flags:
      block_gaming_content, block_illegal_content, block_messaging_content,
      block_pornographic_content, block_shopping_content, block_social_content,
      block_streaming_content, block_violent_content, safe_search_enabled,
      youtube_restricted

    \b
    Requires Eero Plus, and changes apply only while the network's DNS-policy
    subsystem is enabled (premium_dns.dns_policies_enabled).
    """
    pass


@profile_dns_filters_group.command(name="show")
@click.argument("profile_identifier")
@output_option
@network_option
@click.pass_context
def profile_dns_filters_show(
    ctx: click.Context, profile_identifier: str, output: Optional[str], network_id: Optional[str]
) -> None:
    """Show a profile's content-category filters.

    Also shows whether the network's DNS-policy subsystem is enabled
    (premium_dns.dns_policies_enabled), which the filters need to apply.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name

    \b
    Examples:
      eero profile dns filters show "Kids"
      eero profile dns filters show "Kids" --output json
    """
    cli_ctx = apply_options(ctx, output=output, network_id=network_id)
    console = cli_ctx.console
    schema = "eero.profile.dns.filters.show/v1"

    async def run_cmd() -> None:
        async def show(client: EeroClient) -> None:
            target = await _require_profile(client, cli_ctx, profile_identifier, console)

            with cli_ctx.status("Getting content filters..."):
                data = await _read_profile_dns_policies(client, cli_ctx, target["id"])
                subsystem_enabled = await _dns_policies_enabled(client, cli_ctx)

            flags = _unified_content_filters(data) or {}
            unified = data.get("unified_content_filters") if isinstance(data, dict) else None
            filters_set = (
                unified.get("is_content_filters_set") if isinstance(unified, dict) else None
            )
            view = {
                "profile": target.get("name"),
                "dns_policies_enabled": subsystem_enabled,
                "is_content_filters_set": filters_set,
                "filters": {flag: flags.get(flag) for flag in CONTENT_FILTER_FLAGS},
            }

            _warn_if_dns_policies_disabled(cli_ctx, subsystem_enabled)

            if cli_ctx.is_structured_output():
                cli_ctx.render_structured(view, schema)
            elif cli_ctx.is_list_output():
                cli_ctx.renderer.render_text(view, schema)
            else:
                table = Table(title=f"Content Filters: {target.get('name') or profile_identifier}")
                table.add_column("Flag", style="cyan")
                table.add_column("State")
                for flag in CONTENT_FILTER_FLAGS:
                    state = flags.get(flag)
                    if state is None:
                        shown = "[dim]unknown[/dim]"
                    else:
                        shown = "[green]on[/green]" if state else "[dim]off[/dim]"
                    table.add_row(flag, shown)
                console.print(table)
                subsystem = {True: "enabled", False: "disabled", None: "unknown"}[subsystem_enabled]
                console.print(f"[bold]DNS-policy subsystem:[/bold] {subsystem}")
                console.print(f"[dim]{_CONTENT_FILTER_REQUIREMENT}[/dim]")

        await run_with_client(show)

    asyncio.run(run_cmd())


@profile_dns_filters_group.command(name="set")
@click.argument("profile_identifier")
@click.option(
    "--enable",
    "enable_flags",
    multiple=True,
    type=click.Choice(CONTENT_FILTER_FLAGS),
    metavar="FLAG",
    help="Flag to turn on (repeatable)",
)
@click.option(
    "--disable",
    "disable_flags",
    multiple=True,
    type=click.Choice(CONTENT_FILTER_FLAGS),
    metavar="FLAG",
    help="Flag to turn off (repeatable)",
)
@force_option
@network_option
@click.pass_context
def profile_dns_filters_set(
    ctx: click.Context,
    profile_identifier: str,
    enable_flags: Tuple[str, ...],
    disable_flags: Tuple[str, ...],
    force: Optional[bool],
    network_id: Optional[str],
) -> None:
    """Turn a profile's content-category filters on or off.

    Reads the current filters first and sends only the flags that differ;
    flags you do not name are left as they are.

    \b
    Arguments:
      PROFILE_IDENTIFIER  Profile ID or name

    \b
    Flags (for --enable / --disable):
      block_gaming_content, block_illegal_content, block_messaging_content,
      block_pornographic_content, block_shopping_content, block_social_content,
      block_streaming_content, block_violent_content, safe_search_enabled,
      youtube_restricted

    \b
    Requirements and caveats:
      - Eero Plus. Changes apply only while the network's DNS-policy
        subsystem is enabled (premium_dns.dns_policies_enabled); with it
        off, the API accepts the change and applies nothing (seen live);
        the command reads back and exits 6 when a flag did not change.
      - Whether the write applies with the subsystem on has not been
        verified, and whether it restarts any eero has not been
        characterised. Check with `eero profile dns filters show`.

    \b
    Examples:
      eero profile dns filters set "Kids" --enable block_gaming_content
      eero profile dns filters set "Kids" --enable safe_search_enabled \\
          --disable block_social_content
    """
    overlap = sorted(set(enable_flags) & set(disable_flags))
    if overlap:
        raise click.UsageError(
            f"Flag(s) given to both --enable and --disable: {', '.join(overlap)}"
        )
    desired: Dict[str, bool] = {flag: True for flag in enable_flags}
    desired.update({flag: False for flag in disable_flags})
    if not desired:
        raise click.UsageError("Nothing to change: pass at least one --enable or --disable FLAG.")

    cli_ctx = apply_options(ctx, network_id=network_id, force=force)
    console = cli_ctx.err_console
    spec = get_write_spec("profile dns filters set")
    cli_ctx.active_write_spec = spec

    async def run_cmd() -> None:
        async def set_filters(client: EeroClient) -> None:
            target = await _require_profile(client, cli_ctx, profile_identifier, console)

            with cli_ctx.status("Checking the DNS-policy subsystem..."):
                subsystem_enabled = await _dns_policies_enabled(client, cli_ctx)
            console.print(f"[dim]{_CONTENT_FILTER_REQUIREMENT}[/dim]")
            _warn_if_dns_policies_disabled(cli_ctx, subsystem_enabled)

            changes = ", ".join(
                f"{flag}={'on' if state else 'off'}" for flag, state in sorted(desired.items())
            )
            try:
                require_write_confirmation(
                    spec,
                    target=f"{target.get('name') or profile_identifier}: {changes}",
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

            current: Dict[str, Optional[bool]] = {}

            async def read() -> Dict[str, Optional[bool]]:
                with cli_ctx.status("Reading current content filters..."):
                    data = await _read_profile_dns_policies(client, cli_ctx, target["id"])
                flags = _unified_content_filters(data) or {}
                current.update({flag: flags.get(flag) for flag in desired})
                return dict(current)

            async def write() -> Any:
                # Send only what differs (all requested flags under --force
                # when nothing does): the endpoint takes a partial body.
                body = {
                    flag: state for flag, state in desired.items() if current.get(flag) != state
                }
                with cli_ctx.status("Setting content filters..."):
                    try:
                        return await client.set_profile_content_filters(
                            target["id"], body or dict(desired), cli_ctx.network_id
                        )
                    except EeroPremiumRequiredException:
                        cli_ctx.err_console.print(
                            "[yellow]This feature requires Eero Plus[/yellow]"
                        )
                        sys.exit(ExitCode.PREMIUM_REQUIRED)

            wanted: Dict[str, Optional[bool]] = dict(desired)
            written = await write_if_changed(
                read,
                wanted,
                write,
                force=cli_ctx.force,
                console=console,
                read_command=f"eero profile dns filters show {profile_identifier}",
            )
            if not written:
                return

            # A 2xx proves nothing here: with the DNS-policy subsystem off the
            # API accepts the write and changes nothing (observed live on
            # 2026-12-03). Read back and fail instead of reporting success.
            with cli_ctx.status("Reading back content filters..."):
                after = _unified_content_filters(
                    await _read_profile_dns_policies(client, cli_ctx, target["id"])
                )
            not_applied = sorted(
                flag for flag, state in desired.items() if (after or {}).get(flag) is not state
            )
            if not_applied:
                reason = (
                    " because the DNS-policy subsystem is off "
                    "(premium_dns.dns_policies_enabled is false)"
                    if subsystem_enabled is False
                    else ""
                )
                console.print(
                    "[bold red]The API accepted the change but did not apply it"
                    f"{reason}:[/bold red] {', '.join(not_applied)}"
                )
                sys.exit(ExitCode.CONFLICT)

        await run_with_client(set_filters)

    asyncio.run(run_cmd())
