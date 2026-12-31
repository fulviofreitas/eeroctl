"""Table output, panels and messages must show names as they are.

Rich interprets `[tags]` and `:emoji:` codes, so a device called `Printer [lab]` lost part of its
name and one called `Printer [/lab]` crashed the command. See `eeroctl.console`.
"""

import ast
import re
from io import StringIO
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from click.testing import CliRunner
from eero.exceptions import EeroNotFoundException
from rich.panel import Panel

import eeroctl
from eeroctl.commands.troubleshoot import _build_doctor_table
from eeroctl.console import (
    MARKUP_STYLES,
    EeroConsole,
    _own_markup_only,
    _paired_tags,
    escape_data,
    render_markup,
)
from eeroctl.context import EeroCliContext
from eeroctl.formatting.base import build_panel
from eeroctl.formatting.device import create_devices_table
from eeroctl.formatting.eero import create_eeros_table
from eeroctl.formatting.misc import create_blacklist_table
from eeroctl.formatting.network import create_network_table
from eeroctl.formatting.profile import create_profile_devices_table, create_profiles_table
from eeroctl.main import cli

SRC = Path(eeroctl.__file__).parent
TRICKY_NAMES = [
    pytest.param("Lamp [lab]", id="tag"),
    pytest.param("Lamp [/lab]", id="closing-tag"),
    pytest.param("[red] lamp", id="own-style"),
    pytest.param("Lamp [/red]", id="own-closing-tag"),
    pytest.param("Lamp :smile:", id="emoji-code"),
    pytest.param("a\\[lab]\\\\[red]", id="backslashes"),
]
# Only escaped data can hold these: in a message they are the same as eeroctl's own markup.
TRICKY_DATA = [*TRICKY_NAMES, pytest.param("[bold]Qz[/bold]", id="own-pair")]


def _print(*args, **kwargs) -> str:
    console = EeroConsole(file=StringIO(), width=300, **kwargs)
    console.print(*args)
    return console.file.getvalue()


@pytest.mark.parametrize("name", TRICKY_DATA)
def test_escaped_data_prints_literally(name: str):
    assert _print(escape_data(name)) == f"{name}\n"
    assert _print(f"[bold]Name:[/bold] {escape_data(name)} [dim]x[/dim]") == f"Name: {name} x\n"


@pytest.mark.parametrize(
    "name",
    ["Lamp [lab]", "Lamp [/lab]", "[red] lamp", "Lamp :smile:", "[/]", "[@click=x]", "[#fff]"],
)
def test_unescaped_names_in_messages_print_literally(name: str):
    assert _print(f"[red]Device '{name}' not found[/red]") == f"Device '{name}' not found\n"
    assert render_markup(f"[red]{name}[/red]").plain == name


@pytest.mark.parametrize("text", ["[/red] a", "[/red][red]", "[red][/dim]", "[bold][/bold][/bold]"])
def test_stray_tags_never_raise(text: str):
    _print(text)
    render_markup(text)


def test_own_markup_is_still_styled():
    out = _print("[bold red]Error:[/bold red] x", force_terminal=True, color_system="standard")
    assert out == "\x1b[1;31mError:\x1b[0m x\n"


def test_markup_false_prints_everything():
    console = EeroConsole(file=StringIO(), width=80)
    console.print("[red]a[/red] [lab]", markup=False)
    assert console.file.getvalue() == "[red]a[/red] [lab]\n"


def test_escape_data_copies_containers_and_keeps_other_values():
    data = {"[a]": ["[b]", ("[c]", 1)], "n": None, "ok": True}
    assert escape_data(data) == {"\\[a]": ["\\[b]", ("\\[c]", 1)], "n": None, "ok": True}
    assert data == {"[a]": ["[b]", ("[c]", 1)], "n": None, "ok": True}


def _responses(name: str) -> dict:
    """One response per SDK method, with *name* in every free-text field."""
    net = "/2.2/networks/1"
    device = {
        "url": f"{net}/devices/d1",
        "nickname": name,
        "hostname": name,
        "manufacturer": name,
        "mac": "00:00:5e:00:53:01",
        "ip": "192.0.2.1",
        "connected": True,
        "source": {"location": name},
        "profile": {"name": name},
    }
    eero = {
        "url": "/2.2/eeros/11",
        "location": name,
        "model": name,
        "status": "green",
        "ip_address": "192.0.2.2",
        "led_on": True,
    }
    network = {
        "url": net,
        "name": name,
        "status": name,
        "isp_name": name,
        "public_ip": "192.0.2.3",
        "geo_ip": {"isp": name, "city": name},
    }
    profile = {"url": f"{net}/profiles/p1", "name": name, "devices": [device]}
    dns = {"dns": {"mode": name, "default_test_servers": [{"name": name, "ipv4": ["192.0.2.53"]}]}}
    schedule = {"url": f"{net}/s/1", "name": name, "days": ["monday"], "start": "1", "end": "2"}
    account = {
        "name": name,
        "premium_status": name,
        "users": [{"name": name, "email": name, "role": name}],
    }
    return {
        "get_devices": [device],
        "get_device": device,
        "get_eeros": [eero],
        "get_eero": eero,
        "get_networks": {"networks": [network]},
        "get_network": network,
        "get_profiles": [profile],
        "get_profile": profile,
        "get_schedules": [schedule],
        "get_profile_dns_policies": {},
        "get_dns_policy_applications": {"applications": [name]},
        "get_guest_network": {"enabled": True, "name": name},
        "get_forwards": [{"id": "f1", "name": name, "extra": {"n": "x"}}],
        "get_reservations": [{"mac": "m", "ip": "i", "description": name}],
        "get_dns_settings": dns,
        "get_updates": {"has_update": True, "target_firmware": name},
        "get_led_status": {"led_on": True, "led_brightness": name},
        "get_nightlight": {"enabled": True, "brightness": name},
        "get_speed_tests": [{"down": {"value": 1}, "date": name}],
        "get_premium_status": {"plan": name},
        "get_security_settings": {},
        "get_members": {"members": [{"name": name, "email": "a@example.com"}]},
        "get_permissions": {"role": name, "permissions": {name: True}},
        "get_notification_settings": {name: True},
        "get_insights": {"series": [{"insight_type": name, "sum": 1, "values": []}]},
        "get_diagnostics": {},
        "get_routing": {},
        "get_entitlement_features": {},
        "get_account": account,
    }


def _invoke(name: str, args: "list[str]", **methods):
    """Run a command in table format against a fake client that serves `_responses`."""
    client = MagicMock()
    client.is_authenticated = True
    for method, data in _responses(name).items():
        setattr(client, method, AsyncMock(return_value={"meta": {"code": 200}, "data": data}))
    for method, mock in methods.items():
        setattr(client, method, mock)
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    with (
        patch("eeroctl.utils.build_client", return_value=client),
        patch("eeroctl.commands.auth.build_client", return_value=client, create=True),
        patch("eeroctl.utils.prepare_client", AsyncMock()),
        patch("eeroctl.commands.auth.prepare_client", AsyncMock(), create=True),
        # The formatters share one module-level console, so give it the test's stdout and width.
        patch.dict("os.environ", {"COLUMNS": "400"}),
    ):
        return CliRunner().invoke(
            cli,
            ["--no-color", "--network-id", "1", "--output", "table", *args],
            env={"COLUMNS": "400"},
        )


SHOWS_NAME = [
    "device list",
    "device show d1",
    "eero list",
    "eero show 11",
    "eero led show 11",
    "eero nightlight show 11",
    "eero updates show",
    "network list",
    "network show",
    "network premium",
    "network guest show",
    "network forwards list",
    "network forwards show f1",
    "network dhcp reservations",
    "network dhcp leases",
    "network dns show",
    "network dns providers",
    "network speedtest show",
    "network members list",
    "network permissions",
    "network notifications show",
    "profile list",
    "profile show p1",
    "profile apps list p1",
    "profile schedule show p1",
    "profile dns filters show p1",
    "activity history --start 2026-07-01 --end 2026-07-02",
    "activity categories --start 2026-07-01 --end 2026-07-02",
    "troubleshoot connectivity",
    "auth status",
]


@pytest.mark.parametrize("command", SHOWS_NAME)
@pytest.mark.parametrize("name", TRICKY_DATA)
def test_table_commands_show_names_literally(command: str, name: str):
    result = _invoke(name, command.split())
    assert result.exception is None or isinstance(result.exception, SystemExit), result.output
    assert result.exit_code == 0, result.output
    assert name in result.output
    # Every field that shows the name shows all of it, with no visible escape character.
    assert result.output.count("Qz") == (result.output.count(name) if "Qz" in name else 0)
    assert "\\[" not in result.output.replace(name, "")


@pytest.mark.parametrize("name", TRICKY_DATA)
@pytest.mark.parametrize("command", ["ping", "trace"])
def test_troubleshoot_panels_show_the_target_literally(command: str, name: str):
    result = _invoke("x", ["troubleshoot", command, "--target", name, "--from", name])
    assert result.exit_code == 0, result.output
    assert f"Target: {name} " in result.output
    assert f"From: {name} " in result.output


@pytest.mark.parametrize("name", TRICKY_NAMES[:3] + TRICKY_NAMES[4:5])
@pytest.mark.parametrize("command", ["device show", "eero show", "profile show"])
def test_not_found_messages_show_names_literally(command: str, name: str):
    missing = AsyncMock(side_effect=EeroNotFoundException("no such item", 404))
    lookup = f"get_{command.split()[0]}"
    result = _invoke("other", [*command.split(), name], **{lookup: missing})
    assert result.exit_code == 5, result.output
    assert f"'{name}'" in result.output


@pytest.mark.parametrize("name", TRICKY_DATA)
def test_doctor_table_shows_details_literally(name: str):
    assert name in _print(_build_doctor_table([("Network Status", "fail", name)]))


@pytest.mark.parametrize("name", TRICKY_DATA)
def test_formatter_tables_show_names_literally(name: str):
    """Tables that no command uses today, but that the package exports."""
    device = {"nickname": name, "hostname": name}
    assert name in _print(create_profile_devices_table([device]))
    assert name in _print(create_blacklist_table([device]))
    assert name in _print(create_devices_table([device]))
    assert name in _print(create_eeros_table([{"location": name}]))
    assert name in _print(create_network_table([{"name": name}]))
    assert name in _print(create_profiles_table([{"name": name}]))


def _string_literals(tree: ast.AST):
    """Yield (line, text) for each string; interpolated values become `{}`."""
    inside_fstring = {
        id(part)
        for node in ast.walk(tree)
        if isinstance(node, ast.JoinedStr)
        for part in node.values
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            yield (
                node.lineno,
                "".join(
                    part.value if isinstance(part, ast.Constant) else "{}" for part in node.values
                ),
            )
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) not in inside_fstring:
                yield node.lineno, node.value


def test_source_uses_only_known_paired_tags():
    """A style tag that is unknown or unpaired would be printed instead of applied."""
    problems = []
    seen = 0
    for path in SRC.rglob("*.py"):
        for line, text in _string_literals(ast.parse(path.read_text())):
            for match in re.finditer(r"\[(/?)((?:bold |dim |italic )?[a-z]+)\]", text):
                style = match.group(2)
                looks_like_style = style in MARKUP_STYLES or " " in style or match.group(1)
                if not looks_like_style or path.name == "console.py":
                    continue
                seen += 1
                if style not in MARKUP_STYLES or match.start() not in _paired_tags(text):
                    problems.append(f"{path.relative_to(SRC)}:{line}: {match.group(0)}")
    assert seen > 100
    assert problems == []


def test_every_console_is_an_eero_console():
    """A plain `rich` console would interpret markup in names again."""
    found = []
    for path in SRC.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if not isinstance(node, ast.Call):
                continue
            # `Console(...)`, and `partial(Console, ...)` or `default_factory=Console`.
            used = [node.func, *node.args, *(keyword.value for keyword in node.keywords)]
            if any(getattr(item, "id", None) == "Console" for item in used):
                found.append(f"{path.relative_to(SRC)}:{node.lineno}")
    assert found == []


def test_context_consoles_are_eero_consoles():
    context = EeroCliContext()
    assert isinstance(context.console, EeroConsole)
    assert isinstance(context.err_console, EeroConsole)


def test_panel_titles_are_literal():
    """Rich would turn `:smile:` in a `str` title into an emoji."""
    assert build_panel([], "Device: Lamp :smile: [/lab]").title.plain == (
        "Device: Lamp :smile: [/lab]"
    )


def test_interpolated_panel_titles_are_rendered_by_eeroctl():
    """Rich parses a `str` panel title itself, without asking the console."""
    found = [
        f"{path.relative_to(SRC)}:{node.lineno}"
        for path in SRC.rglob("*.py")
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Panel"
        for keyword in node.keywords
        if keyword.arg == "title" and isinstance(keyword.value, ast.JoinedStr)
    ]
    assert found == []


def test_status_message_is_literal():
    status = EeroCliContext(output_format="table").status("Verifying [lab] [/x] :smile:...")
    assert status.status.plain == "Verifying [lab] [/x] :smile:..."


def test_panel_with_own_markup_round_trips():
    title = render_markup("Profile: Kids [/lab]")
    out = _print(Panel("[bold]a:[/bold] [lab]", title=title, width=60))
    assert "Profile: Kids [/lab]" in out and "a: [lab]" in out
    assert _own_markup_only("[bold]a[/bold]") == "[bold]a[/bold]"
