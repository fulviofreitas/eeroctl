"""Commands that print data honor `yaml` and `text`, not only `json`."""

import ast
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from click.testing import CliRunner

import eeroctl
from eeroctl.main import cli

LOADERS = {"json": json.loads, "yaml": yaml.safe_load}


# `get_premium_status` and `get_security_settings` return the full network record.
PII = {
    "owner_email": "PII@example.com",
    "contact": {"phone": "PII"},
    "auth_code": "PII",
    "session_id": "PII",
}


def _ok(data):
    return {"meta": {"code": 200}, "data": data}


EERO = {"url": "/2.2/eeros/1", "serial": "S1", "location": "Office"}
FORWARD = {"id": "7", "url": "/2.2/networks/1/forwards/7", "description": "ssh"}
DEVICE = {
    "url": "/2.2/networks/1/devices/aa",
    "mac": "00:00:5e:00:53:01",
    "ip": "192.0.2.10",
    "hostname": "printer",
}
PROFILE = {"url": "/2.2/networks/1/profiles/5", "name": "Kids"}
RESPONSES = {
    "get_eeros": _ok([EERO]),
    "get_eero": _ok(EERO),
    "get_led_status": _ok({"led_on": True, "led_brightness": 42}),
    "get_nightlight": _ok({"enabled": True, "brightness": 42}),
    "get_updates": _ok({"has_update": True, "target_firmware": "v9"}),
    "get_backup_internet": _ok({"backup_internet_enabled": True}),
    "get_devices": _ok([DEVICE]),
    "get_reservations": _ok([{"mac": "00:00:5e:00:53:01", "ip": "192.0.2.10"}]),
    "get_forwards": _ok([FORWARD]),
    "get_premium_status": _ok({"active": True, "plan": "plus", "api_token": "SENTINEL", **PII}),
    "get_security_settings": _ok({"wpa3": True, "password": "SENTINEL", **PII}),
    "get_network": _ok({"ddns": {"psk": "SENTINEL", "enabled": True}}),
    "get_sqm_settings": _ok({"sqm": True}),
    "get_speed_tests": _ok([{"down": {"value": 940}, "date": "2026-01-01T00:00:00Z"}]),
    "get_profiles": _ok([PROFILE]),
    "get_dns_policy_applications": _ok({"applications": ["youtube"], "blocked": ["youtube"]}),
}
SHOW_COMMANDS = [
    pytest.param("eero.led", ["eero", "led", "show", "Office"], id="led-show"),
    pytest.param("eero.nightlight", ["eero", "nightlight", "show", "Office"], id="nightlight-show"),
    pytest.param("eero.updates", ["eero", "updates", "show"], id="updates-show"),
    pytest.param("network.backup", ["network", "backup", "show"], id="backup-show"),
    pytest.param("network.dhcp", ["network", "dhcp", "leases"], id="dhcp-leases"),
    pytest.param("network.dhcp", ["network", "dhcp", "reservations"], id="dhcp-reservations"),
    pytest.param("network.forwards", ["network", "forwards", "list"], id="forwards-list"),
    pytest.param("network.forwards", ["network", "forwards", "show", "7"], id="forwards-show"),
    pytest.param("network.base", ["network", "premium"], id="premium"),
    pytest.param("network.security", ["network", "security", "show"], id="security-show"),
    pytest.param("network.sqm", ["network", "sqm", "show"], id="sqm-show"),
    pytest.param("network.speedtest", ["network", "speedtest", "show"], id="speedtest-show"),
    pytest.param("profile", ["profile", "schedule", "show", "Kids"], id="schedule-show"),
    pytest.param("profile", ["profile", "apps", "list", "Kids"], id="apps-list"),
]


def _invoke(module: str, args: list[str], fmt: str):
    client = MagicMock()
    for name, response in RESPONSES.items():
        setattr(client, name, AsyncMock(return_value=response))
    client.run_speed_test = AsyncMock(return_value=_ok(None))

    async def run_with_client(func):
        await func(client)

    schedules = AsyncMock(return_value=[{"name": "Bedtime", "start": "21:00", "end": "07:00"}])
    with (
        patch(f"eeroctl.commands.{module}.run_with_client", run_with_client),
        patch("eeroctl.commands.profile._read_schedules", schedules),
    ):
        result = CliRunner().invoke(
            cli, ["--no-color", "--network-id", "1", "--output", fmt, *args]
        )
    assert result.exit_code == 0, result.output
    assert "SENTINEL" not in result.output
    return result.stdout


@pytest.mark.parametrize(("module", "args"), SHOW_COMMANDS)
def test_yaml_matches_json(module: str, args: list[str]):
    as_json, as_yaml = (LOADERS[f](_invoke(module, args, f)) for f in ("json", "yaml"))
    assert as_yaml["schema"] == as_json["schema"]
    assert as_yaml["data"] == as_json["data"]
    assert as_yaml["data"]


@pytest.mark.parametrize(("module", "args"), SHOW_COMMANDS)
def test_text_prints_key_value_lines(module: str, args: list[str]):
    out = _invoke(module, args, "text")
    assert ": " in out
    assert not set("╭│┃┏") & set(out), out


@pytest.mark.parametrize("fmt", ["text", "list", "table"])
@pytest.mark.parametrize(
    ("module", "args"),
    [
        ("network.base", ["network", "premium"]),
        ("network.security", ["network", "security", "show"]),
    ],
)
def test_human_formats_redact_contact_data(module: str, args: list[str], fmt: str):
    assert "PII" not in _invoke(module, args, fmt)


def test_speedtest_run():
    args = ["network", "speedtest", "run"]
    assert yaml.safe_load(_invoke("network.speedtest", args, "yaml"))["data"] == {}
    assert "Speed test started" in _invoke("network.speedtest", args, "text")


def test_no_command_checks_for_json_alone():
    """A command that handles `json` must handle `yaml` in the same condition."""
    offenders = []
    for path in (Path(eeroctl.__file__).parent / "commands").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.If):
                test = ast.unparse(node.test)
                if "is_json_output" in test and "is_yaml_output" not in test:
                    offenders.append(f"{path.name}:{node.lineno}")
    assert offenders == []
