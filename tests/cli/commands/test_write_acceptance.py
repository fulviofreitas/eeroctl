"""Every write command reports the outcome its response actually describes.

Write commands used to test ``meta.code == 200 or result``. Any non-empty dict
is truthy, so an envelope carrying an error code was reported as a success.
They now all go through ``eeroctl.utils.write_accepted``.
"""

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from click.testing import CliRunner

import eeroctl
from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli

# Responses to the reads some commands issue before writing.
READS: Dict[str, Any] = {
    "get_eero": {"url": "/2.2/networks/net1/eeros/123", "location": "Office", "serial": "S1"},
    "get_devices": [
        {
            "url": "/2.2/networks/net1/devices/dev1",
            "mac": "AA:BB:CC:DD:EE:FF",
            "nickname": "MyPhone",
            "hostname": "myphone",
            "connected": True,
        }
    ],
    "get_profiles": [{"url": "/2.2/networks/net1/profiles/p1", "name": "Kids"}],
    "get_schedules": [{"url": "/2.2/networks/net1/profiles/p1/schedules/s2", "name": "Bedtime"}],
    "get_dns_policy_applications": {"applications": ["facebook"], "categories_list": []},
    "get_dns_settings": {
        "dns": {
            "mode": "custom",
            "custom": {"ips": ["9.9.9.9"]},
            "default_test_servers": [
                {"name": "Cloudflare", "ipv4": ["1.1.1.1", "1.0.0.1"], "ipv6": []}
            ],
        },
        "ipv6": {},
    },
}

# (arguments, prompt input, SDK write method, SDK reads issued first)
Write = Tuple[List[str], Optional[str], str, Tuple[str, ...]]
WRITES: List[Write] = [
    (["network", "rename", "--name", "Home", "--force"], None, "set_network_name", ()),
    (["--force", "profile", "create", "Teens"], None, "create_profile", ()),
    (["account", "email", "set", "jane@example.com", "--force"], None, "set_account_email", ()),
    (["account", "email", "verify", "123456", "--force"], None, "verify_account_email", ()),
    (["account", "phone", "set", "+15551234567", "--force"], None, "set_account_phone", ()),
    (["account", "phone", "verify", "123456", "--force"], None, "verify_account_phone", ()),
    (
        [
            "account",
            "push",
            "set",
            "--set",
            "device_offline=true",
            "--set",
            "weekly_digest=0",
            "--force",
        ],
        None,
        "set_push_settings",
        (),
    ),
    (
        ["--force", "device", "rename", "MyPhone", "--name", "Phone"],
        None,
        "set_device_nickname",
        ("get_devices",),
    ),
    (
        ["device", "wan-access", "MyPhone", "--deny"],
        "REBOOT\n",
        "set_device_secondary_wan_access",
        ("get_devices",),
    ),
    (
        [
            "eero",
            "led",
            "cycle",
            "123",
            "--colors",
            "red,blue",
            "--duration",
            "10s",
            "--time-per-color",
            "1s",
        ],
        None,
        "led_cycle",
        ("get_eero",),
    ),
    (["eero", "location", "set", "123", "Kitchen", "--force"], None, "set_location", ("get_eero",)),
    (
        ["eero", "nightlight", "brightness", "123", "40"],
        None,
        "set_nightlight_brightness",
        ("get_eero",),
    ),
    (["eero", "nightlight", "on", "123"], None, "set_nightlight", ("get_eero",)),
    (
        ["eero", "nightlight", "override", "123", "--brightness", "50"],
        None,
        "nightlight_override",
        ("get_eero",),
    ),
    (
        ["eero", "nightlight", "schedule", "123", "--on", "20:00", "--off", "06:00"],
        None,
        "set_nightlight_schedule",
        ("get_eero",),
    ),
    (["eero", "port", "123", "1", "ENABLE_PORT", "--force"], None, "port_action", ("get_eero",)),
    (["eero", "ports", "cycle", "123", "--force"], None, "node_action", ("get_eero",)),
    (
        ["eero", "pppoe", "set", "123", "--username", "isp-user", "--force"],
        "isp-pass\nisp-pass\n",
        "set_pppoe",
        ("get_eero",),
    ),
    (["eero", "reboot", "123", "--force"], None, "reboot_eero", ("get_eero",)),
    (["eero", "updates", "apply"], "REBOOT\n", "apply_update", ()),
    (
        ["network", "backup", "access-points", "add", "--ssid", "Guest", "--force"],
        "hunter22\nhunter22\n",
        "add_backup_access_point",
        (),
    ),
    (
        ["network", "backup", "access-points", "check", "--force"],
        None,
        "backup_connectivity_check",
        (),
    ),
    (
        ["network", "backup", "access-points", "delete", "bap1", "--force"],
        None,
        "delete_backup_access_point",
        (),
    ),
    (
        ["network", "backup", "access-points", "discover", "--start", "--force"],
        None,
        "start_backup_ssid_discovery",
        (),
    ),
    (
        ["network", "backup", "access-points", "rearrange", "bap2", "bap1", "--force"],
        None,
        "rearrange_backup_access_points",
        (),
    ),
    (
        ["network", "backup", "access-points", "update", "bap1", "--password", "--force"],
        "newsecret\nnewsecret\n",
        "update_backup_access_point",
        (),
    ),
    (
        ["network", "dhcp", "connection-mode", "set", "BRIDGE"],
        "REBOOT\n",
        "set_connection_mode",
        (),
    ),
    (
        ["network", "dhcp", "nat-randomization", "enable"],
        "REBOOT\n",
        "set_nat_port_randomization",
        (),
    ),
    (
        [
            "network",
            "dhcp",
            "reservation",
            "create",
            "--config-json",
            '{"mac": "AA:BB:CC:DD:EE:FF", "ip": "10.0.0.5"}',
            "--force",
        ],
        None,
        "create_reservation",
        (),
    ),
    (["network", "dhcp", "reservation", "delete", "r1", "--force"], None, "delete_reservation", ()),
    (
        [
            "network",
            "dhcp",
            "reservation",
            "update",
            "r1",
            "--config-json",
            '{"ip": "10.0.0.9"}',
            "--force",
        ],
        None,
        "update_reservation",
        (),
    ),
    (["network", "dhcp", "set", "--mode", "manual"], "REBOOT\n", "set_dhcp", ()),
    (["network", "dns", "caching", "enable", "--force"], None, "set_dns_caching", ()),
    (["network", "dns", "clear"], "REBOOT\n", "clear_custom_dns", ("get_dns_settings",)),
    (
        ["network", "dns", "mode", "set", "cloudflare", "--force"],
        None,
        "set_custom_dns_ipv4",
        ("get_dns_settings",),
    ),
    (["network", "dns", "policy", "allow", "example.com", "--force"], None, "allow_domain", ()),
    (
        ["network", "dns", "policy", "allow-cnames", "a.example.com", "b.example.com", "--force"],
        None,
        "allow_cnames",
        (),
    ),
    (["network", "dns", "policy", "block", "example.com", "--force"], None, "block_domain", ()),
    (
        [
            "network",
            "forwards",
            "create",
            "--config-json",
            '{"name": "SSH", "external_port": 22}',
            "--force",
        ],
        None,
        "create_forward",
        (),
    ),
    (["network", "forwards", "delete", "fwd1", "--force"], None, "delete_forward", ()),
    (
        ["network", "forwards", "update", "fwd1", "--config-json", '{"name": "SSH2"}', "--force"],
        None,
        "update_forward",
        (),
    ),
    (["network", "guest", "password", "clear", "--force"], None, "clear_guest_password", ()),
    (
        ["network", "guest", "password", "set", "--password", "hunter2", "--force"],
        None,
        "set_guest_password",
        (),
    ),
    (["network", "guest", "set", "--name", "Guest WiFi", "--force"], None, "set_guest_network", ()),
    (["network", "members", "cancel-pending-admin", "--force"], None, "cancel_pending_admin", ()),
    (
        ["network", "members", "invite", "create", "--role", "admin", "--force"],
        None,
        "create_invite",
        (),
    ),
    (["network", "members", "invite", "delete", "inv1", "--force"], None, "delete_invite", ()),
    (
        ["network", "members", "invite", "respond", "inv1", "--accept", "--force"],
        None,
        "respond_to_invite",
        (),
    ),
    (
        ["network", "members", "invite", "update", "inv1", "--nickname", "New nickname", "--force"],
        None,
        "update_invite",
        (),
    ),
    (["network", "members", "promote", "mem1", "--force"], None, "promote_member", ()),
    (["network", "members", "remove-admin", "user1"], "REMOVE\n", "remove_admin", ()),
    (["network", "notifications", "mark-read", "--force"], None, "mark_notifications_read", ()),
    (["network", "password", "clear"], "DISCONNECT\n", "clear_network_password", ()),
    (
        ["network", "password", "set", "--force"],
        "prompted-secret\nprompted-secret\n",
        "set_network_password",
        (),
    ),
    (
        [
            "network",
            "power-saving",
            "schedules",
            "create",
            "--name",
            "Night",
            "--day",
            "mon",
            "--start-time",
            "23:00",
            "--end-time",
            "06:00",
            "--force",
        ],
        None,
        "create_power_saving_schedule",
        (),
    ),
    (
        ["network", "power-saving", "schedules", "delete", "sched1", "--force"],
        None,
        "delete_power_saving_schedule",
        (),
    ),
    (
        [
            "network",
            "power-saving",
            "schedules",
            "update",
            "sched1",
            "--end-time",
            "07:00",
            "--force",
        ],
        None,
        "update_power_saving_schedule",
        (),
    ),
    (["network", "reboot", "--force"], None, "reboot_network", ()),
    (["network", "subnets", "delete", "guest"], "REBOOT\n", "delete_subnet", ()),
    (
        [
            "network",
            "subnets",
            "filters",
            "set",
            "sub1",
            "--config-json",
            '{"content_filters": {}, "subnets": ["sub1"]}',
            "--force",
        ],
        None,
        "set_subnet_content_filters",
        (),
    ),
    (
        ["network", "subnets", "set", "--config-json", '{"subnet_type": "guest"}'],
        "REBOOT\n",
        "set_subnets_config",
        (),
    ),
    (["network", "thread", "set", "--credential-syncing", "--force"], None, "update_thread", ()),
    (
        ["network", "thread", "set", "--regenerate", "--force"],
        None,
        "regenerate_thread_credentials",
        (),
    ),
    (
        ["network", "wan", "multistaticip", "set", "--config-json", '{"enabled": true}'],
        "REBOOT\n",
        "set_multistaticip",
        (),
    ),
    (
        ["network", "wan", "secondary", "set", "--config-json", '{"enabled": true}'],
        "REBOOT\n",
        "set_secondary_wan_config",
        (),
    ),
    (
        ["profile", "apps", "block", "Kids", "tiktok", "--force"],
        None,
        "set_profile_blocked_applications",
        ("get_profiles", "get_dns_policy_applications"),
    ),
    (["profile", "delete", "Kids", "--force"], None, "delete_profile", ("get_profiles",)),
    (
        ["profile", "dns", "allow", "Kids", "example.com", "--force"],
        None,
        "allow_domain_for_profiles",
        ("get_profiles",),
    ),
    (
        ["profile", "dns", "block", "Kids", "example.com", "--force"],
        None,
        "block_domain_for_profiles",
        ("get_profiles",),
    ),
    (
        ["profile", "rename", "Kids", "Teens", "--force"],
        None,
        "rename_profile",
        ("get_profiles",),
    ),
    (
        ["profile", "schedule", "delete", "Kids", "s2", "--force"],
        None,
        "delete_schedule",
        ("get_profiles", "get_schedules"),
    ),
    (["troubleshoot", "diagnostics", "run"], None, "run_diagnostics", ()),
]


def _run(write: Write, response: Any) -> Tuple[Any, AsyncMock]:
    """Invoke a write command with *response* as the SDK's answer to the write."""
    args, prompt_input, method, reads = write
    client = MagicMock()
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=None)
    client.is_authenticated = True
    for name in reads:
        setattr(client, name, AsyncMock(return_value={"meta": {"code": 200}, "data": READS[name]}))
    write_mock = AsyncMock(return_value=response)
    setattr(client, method, write_mock)

    with patch("eeroctl.utils.EeroClient", return_value=client):
        result = CliRunner().invoke(cli, args, input=prompt_input)
    return result, write_mock


@pytest.mark.parametrize("write", WRITES, ids=lambda write: write[2])
def test_error_code_in_envelope_is_a_failure(write: Write) -> None:
    result, write_mock = _run(write, {"meta": {"code": 500}, "data": {}})

    write_mock.assert_awaited_once()
    assert result.exit_code == ExitCode.GENERIC_ERROR, result.output
    # Click also reports exit code 1 for an unhandled exception.
    assert isinstance(result.exception, SystemExit)


@pytest.mark.parametrize("write", WRITES, ids=lambda write: write[2])
def test_empty_body_is_a_success(write: Write) -> None:
    """The SDK returns ``{}`` only for a 204 or an empty 2xx body."""
    result, write_mock = _run(write, {})

    write_mock.assert_awaited_once()
    assert result.exit_code == ExitCode.SUCCESS, result.output


@pytest.mark.parametrize(
    ("responses", "exit_code"),
    [
        ([], ExitCode.SUCCESS),
        ([{}, {"meta": {"code": 200}}], ExitCode.SUCCESS),
        ([{"meta": {"code": 200}}, {"meta": {"code": 500}}], ExitCode.GENERIC_ERROR),
    ],
)
def test_schedule_clear_checks_every_response(responses: List[Any], exit_code: int) -> None:
    """Clearing a schedule returns one response per deleted entry."""
    write: Write = (
        ["profile", "schedule", "clear", "Kids", "--force"],
        None,
        "clear_profile_schedule",
        ("get_profiles",),
    )
    result, write_mock = _run(write, responses)

    write_mock.assert_awaited_once()
    assert result.exit_code == exit_code, result.output


@pytest.mark.parametrize("output", ["table", "list", "json", "yaml", "text"])
def test_profile_create_with_empty_body_reports_the_name(output: str) -> None:
    write: Write = (
        ["--force", "--output", output, "profile", "create", "Teens"],
        None,
        "create_profile",
        (),
    )
    result, _ = _run(write, {})

    assert result.exit_code == ExitCode.SUCCESS, result.output
    assert "Teens" in result.output


def test_no_command_infers_success_from_truthiness() -> None:
    """Keep ``... or result`` from coming back in a new command."""
    pattern = re.compile(r"\bor (?:result\b|bool\(result\))")
    commands = Path(eeroctl.__file__).parent / "commands"

    offenders = [
        f"{path.relative_to(commands)}:{number}"
        for path in sorted(commands.rglob("*.py"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line)
    ]

    assert offenders == []
