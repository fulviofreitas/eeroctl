"""Regression tests for issue #168: Wi-Fi passwords must never be printed.

Tests cover, for `network show`, `network security show`, `network premium`,
`network backup access-points list` and `network subnets show`:
- no plaintext password on stdout or stderr in any output format
- json emits "********" for a set password and null for an unset one, leaving
  every other field unchanged

All values are invented sentinels.
"""

import json
from typing import Any, Dict, List, Optional
from unittest.mock import AsyncMock, patch

import pytest
from click.testing import CliRunner

from eeroctl.main import cli

MAIN_PW = "SENTINEL-main-4f1a"
GUEST_PW = "SENTINEL-guest-9c2b"
BACKUP_PW = "SENTINEL-backup-7d3e"
SUBNET_A_PW = "SENTINEL-subnet-a-1b8f"
SUBNET_B_PW = "SENTINEL-subnet-b-6a05"
ALL_PASSWORDS = (MAIN_PW, GUEST_PW, BACKUP_PW, SUBNET_A_PW, SUBNET_B_PW)

COMMANDS = {
    "show": ["network", "show"],
    "security": ["network", "security", "show"],
    "premium": ["network", "premium"],
    "backup": ["network", "backup", "access-points", "list"],
    "subnets": ["network", "subnets", "show"],
}


def _envelope(data: Dict[str, Any]) -> Dict[str, Any]:
    return {"meta": {"code": 200}, "data": data}


def _payloads(passwords: List[Optional[str]]) -> Dict[str, Dict[str, Any]]:
    """Each mocked client method's `data`, carrying the given passwords."""
    main, guest, backup, subnet_a, subnet_b = passwords
    return {
        "get_network": {
            "id": "1",
            "name": "Invented Home",
            "password": main,
            "guest_network": {"enabled": True, "name": "Invented Guest", "password": guest},
            "ddns": {"enabled": True, "subdomain": "invented", "password": main},
            "passpoint": {"enabled": False, "password": backup},
        },
        "get_security_settings": {"wpa3": True, "password": main},
        "get_premium_status": {"active": True, "plan": "invented-plan", "password": main},
        "list_backup_access_points": {
            "access_points": [{"ssid": "Invented-Backup", "enabled": True, "password": backup}]
        },
        "get_subnets_config": {
            "subnets": [
                {"id": "a", "ssid": "Invented-A", "password": subnet_a},
                {"id": "b", "ssid": "Invented-B", "password": subnet_b},
            ]
        },
    }


def _wire(client: AsyncMock, passwords: List[Optional[str]]) -> None:
    for method, data in _payloads(passwords).items():
        setattr(client, method, AsyncMock(return_value=_envelope(data)))


def _run_json(runner: CliRunner, command: str) -> Dict[str, Any]:
    result = runner.invoke(cli, ["--output", "json", *COMMANDS[command]])
    assert result.exit_code == 0, result.output
    data: Dict[str, Any] = json.loads(result.stdout)["data"]
    return data


class TestNoPlaintextPassword:
    """No command prints a password, whatever the output format."""

    @pytest.mark.parametrize("output_format", ["table", "list", "json", "yaml", "text"])
    @pytest.mark.parametrize("command", list(COMMANDS))
    def test_password_never_printed(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        command: str,
        output_format: str,
    ):
        _wire(mock_client, list(ALL_PASSWORDS))

        result = cli_runner.invoke(cli, ["--output", output_format, *COMMANDS[command]])

        assert result.exit_code == 0, result.output
        assert result.stdout.strip()
        for password in ALL_PASSWORDS:
            assert password not in result.stdout
            assert password not in result.stderr


@pytest.mark.parametrize(
    ("passwords", "expected"),
    [(list(ALL_PASSWORDS), "********"), ([None] * 5, None)],
    ids=["set", "unset"],
)
class TestJsonMasking:
    """json masks passwords and leaves every other field as it was."""

    def test_network_show(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        passwords: List[Optional[str]],
        expected: Optional[str],
    ):
        _wire(mock_client, passwords)

        data = _run_json(cli_runner, "show")

        assert data["guest_network_password"] == expected
        assert data["ddns"] == {"enabled": True, "subdomain": "invented", "password": expected}
        assert data["id"] == "1"
        assert data["name"] == "Invented Home"
        assert data["guest_network_enabled"] is True
        assert data["guest_network_name"] == "Invented Guest"
        assert "_raw" not in data

    def test_security_show(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        passwords: List[Optional[str]],
        expected: Optional[str],
    ):
        _wire(mock_client, passwords)

        data = _run_json(cli_runner, "security")

        assert data == {
            "wpa3": True,
            "password": expected,
            "mlo_mode": None,
            "passpoint": {"enabled": False, "password": expected},
            "proxied_nodes": None,
            "hide_5g": None,
            "ddns": {"enabled": True, "subdomain": "invented", "password": expected},
        }

    def test_premium(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        passwords: List[Optional[str]],
        expected: Optional[str],
    ):
        _wire(mock_client, passwords)

        data = _run_json(cli_runner, "premium")

        assert data == {
            "active": True,
            "is_active": True,
            "plan": "invented-plan",
            "password": expected,
        }

    def test_backup_access_points_list(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        passwords: List[Optional[str]],
        expected: Optional[str],
    ):
        _wire(mock_client, passwords)

        data = _run_json(cli_runner, "backup")

        assert data == {
            "access_points": [{"ssid": "Invented-Backup", "enabled": True, "password": expected}]
        }

    def test_subnets_show(
        self,
        cli_runner: CliRunner,
        mock_client: AsyncMock,
        passwords: List[Optional[str]],
        expected: Optional[str],
    ):
        _wire(mock_client, passwords)

        data = _run_json(cli_runner, "subnets")

        assert data == {
            "subnets": [
                {"id": "a", "ssid": "Invented-A", "password": expected},
                {"id": "b", "ssid": "Invented-B", "password": expected},
            ]
        }


@pytest.mark.parametrize(
    "config",
    [
        {"password": "********"},
        {"subnets": [{"id": "a", "password": "********"}]},
        {"wifi": {"Pre-Shared-Key": "********"}},
    ],
    ids=["top", "nested-list", "key-variant"],
)
def test_subnets_set_rejects_masked_password(
    cli_runner: CliRunner, mock_client: AsyncMock, config: Dict[str, Any]
):
    result = cli_runner.invoke(
        cli, ["network", "subnets", "set", "--config-json", json.dumps(config), "--force"]
    )

    assert result.exit_code == 2, result.output
    assert "masked password" in result.stderr
    assert mock_client.method_calls == []


def test_subnets_set_accepts_asterisks_outside_password_keys(
    cli_runner: CliRunner, mock_client: AsyncMock
):
    config = {"name": "********", "password": "SENTINEL-real-********"}
    mock_client.set_subnets_config = AsyncMock(return_value=_envelope({}))

    result = cli_runner.invoke(
        cli, ["network", "subnets", "set", "--config-json", json.dumps(config), "--force"]
    )

    assert result.exit_code == 0, result.output
    mock_client.set_subnets_config.assert_awaited_once()


@pytest.mark.parametrize("output_format", ["list", "text"])
def test_security_list_keeps_extras_redacted(
    cli_runner: CliRunner, mock_client: AsyncMock, output_format: str
):
    _wire(mock_client, [None] * 5)

    result = cli_runner.invoke(cli, ["--output", output_format, *COMMANDS["security"]])

    assert result.exit_code == 0, result.output
    assert "<redacted>" in result.stdout
    assert "********" not in result.stdout


PASSWORD_SETTERS = {
    "network": ["network", "password", "set"],
    "guest-password": ["network", "guest", "password", "set"],
    "guest-set": ["network", "guest", "set"],
    "backup-add": ["network", "backup", "access-points", "add", "--ssid", "Invented"],
    "backup-update": ["network", "backup", "access-points", "update", "ap1"],
    "pppoe": ["eero", "pppoe", "set", "Invented Node", "--username", "you@example.com"],
}


@pytest.mark.parametrize("setter", list(PASSWORD_SETTERS))
def test_setter_rejects_masked_password_option(
    cli_runner: CliRunner, mock_client: AsyncMock, setter: str
):
    with patch("eeroctl.safety.Confirm.ask") as confirm, patch("click.prompt") as prompt:
        result = cli_runner.invoke(cli, [*PASSWORD_SETTERS[setter], "--password", "********"])

    assert result.exit_code == 2, result.output
    assert "masked placeholder" in result.stderr
    confirm.assert_not_called()
    prompt.assert_not_called()
    assert mock_client.method_calls == []


@pytest.mark.parametrize("setter", [s for s in PASSWORD_SETTERS if s != "guest-set"])
def test_setter_rejects_masked_password_prompt(
    cli_runner: CliRunner, mock_client: AsyncMock, setter: str
):
    args = [*PASSWORD_SETTERS[setter], "--force"]
    if setter == "backup-update":
        args.append("--password")

    with patch("click.prompt", return_value="********") as prompt:
        result = cli_runner.invoke(cli, args)

    assert result.exit_code == 2, result.output
    assert "masked placeholder" in result.stderr
    prompt.assert_called_once()
    assert mock_client.method_calls == []


@pytest.mark.parametrize("output_format", ["table", "list", "json", "yaml", "text"])
def test_dhcp_show_masks_secrets(cli_runner: CliRunner, mock_client: AsyncMock, output_format: str):
    data = {
        "connection": {"mode": "NAT", "password": MAIN_PW},
        "lease": {"token": GUEST_PW},
        "ip_settings": {"client_secret": BACKUP_PW},
    }
    mock_client.get_network = AsyncMock(return_value=_envelope(data))

    result = cli_runner.invoke(cli, ["--output", output_format, "network", "dhcp", "show"])

    assert result.exit_code == 0, result.output
    assert result.stdout.strip()
    for secret in (MAIN_PW, GUEST_PW, BACKUP_PW):
        assert secret not in result.stdout
