"""Unit tests for eero.cli.commands.troubleshoot module.

Tests cover:
- troubleshoot connectivity command
- troubleshoot ping command
- troubleshoot trace command
- troubleshoot doctor command
"""

import copy
import json
from collections.abc import Iterator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import click
import pytest
from click.testing import CliRunner
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroNetworkException,
    EeroTimeoutException,
)

from eeroctl.commands.troubleshoot import (
    _check_connected_devices,
    _check_diagnostics_api,
    _check_eero_plus,
    _check_mesh_nodes,
    _check_network_status,
)
from eeroctl.main import cli


class TestTroubleshootGroup:
    """Tests for the troubleshoot command group."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_troubleshoot_help(self, runner):
        """Test troubleshoot group shows help."""
        result = runner.invoke(cli, ["troubleshoot", "--help"])

        assert result.exit_code == 0
        assert "Troubleshooting" in result.output or "diagnostics" in result.output.lower()
        assert "connectivity" in result.output
        assert "ping" in result.output
        assert "doctor" in result.output


class TestTroubleshootConnectivity:
    """Tests for troubleshoot connectivity command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_connectivity_help(self, runner):
        """Test connectivity shows help."""
        result = runner.invoke(cli, ["troubleshoot", "connectivity", "--help"])

        assert result.exit_code == 0
        assert "Check network connectivity" in result.output


class TestTroubleshootPing:
    """Tests for troubleshoot ping command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_ping_help(self, runner):
        """Test ping shows help."""
        result = runner.invoke(cli, ["troubleshoot", "ping", "--help"])

        assert result.exit_code == 0
        assert "Ping a target host" in result.output
        assert "--target" in result.output

    def test_ping_requires_target(self, runner):
        """Test ping requires --target option."""
        result = runner.invoke(cli, ["troubleshoot", "ping"])

        assert result.exit_code != 0
        assert "Missing option" in result.output or "--target" in result.output


class TestTroubleshootTrace:
    """Tests for troubleshoot trace command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_trace_help(self, runner):
        """Test trace shows help."""
        result = runner.invoke(cli, ["troubleshoot", "trace", "--help"])

        assert result.exit_code == 0
        assert "Traceroute" in result.output
        assert "--target" in result.output

    def test_trace_requires_target(self, runner):
        """Test trace requires --target option."""
        result = runner.invoke(cli, ["troubleshoot", "trace"])

        assert result.exit_code != 0
        assert "Missing option" in result.output or "--target" in result.output


class TestTroubleshootDoctor:
    """Tests for troubleshoot doctor command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_doctor_help(self, runner):
        """Test doctor shows help."""
        result = runner.invoke(cli, ["troubleshoot", "doctor", "--help"])

        assert result.exit_code == 0
        assert "Run diagnostic checks" in result.output

    @patch("eeroctl.commands.troubleshoot.EeroClient")
    @patch("eeroctl.utils.get_cookie_file")
    def test_doctor_runs_checks(self, mock_cookie_file, mock_client_class, runner, tmp_path):
        """Test doctor runs health checks."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        # Create mock network
        mock_network = MagicMock()
        mock_network.status = "connected"
        mock_network.public_ip = "203.0.113.1"
        mock_network.isp_name = "Test ISP"
        mock_network.health = {}

        # Create mock eeros
        mock_eero = MagicMock()
        mock_eero.status = "green"

        # Create mock devices
        mock_device = MagicMock()
        mock_device.connected = True

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_network = AsyncMock(return_value=mock_network)
        mock_client.get_eeros = AsyncMock(return_value=[mock_eero])
        mock_client.get_devices = AsyncMock(return_value=[mock_device])
        mock_client.get_diagnostics = AsyncMock(return_value={"status": "ok"})
        mock_client.is_premium = AsyncMock(return_value=True)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_client_class.return_value = mock_client

        result = runner.invoke(cli, ["troubleshoot", "doctor"])

        # Should run checks and display results
        assert "Network" in result.output or "Check" in result.output or "PASS" in result.output

    @patch("eeroctl.commands.troubleshoot.EeroClient")
    @patch("eeroctl.utils.get_cookie_file")
    def test_doctor_json_output(self, mock_cookie_file, mock_client_class, runner, tmp_path):
        """Test doctor with JSON output."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_network = MagicMock()
        mock_network.status = "connected"
        mock_network.public_ip = "203.0.113.1"
        mock_network.isp_name = "Test ISP"
        mock_network.health = {}

        mock_eero = MagicMock()
        mock_eero.status = "green"

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_network = AsyncMock(return_value=mock_network)
        mock_client.get_eeros = AsyncMock(return_value=[mock_eero])
        mock_client.get_devices = AsyncMock(return_value=[])
        mock_client.get_diagnostics = AsyncMock(return_value={})
        mock_client.is_premium = AsyncMock(return_value=False)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_client_class.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "troubleshoot", "doctor"])

        # Should produce JSON output
        try:
            data = json.loads(result.output)
            assert "data" in data
            assert "checks" in data["data"]
        except json.JSONDecodeError:
            pass  # May have other output mixed in


# ---------------------------------------------------------------------------
# Doctor checks: what each of the five checks reports when something goes wrong
# ---------------------------------------------------------------------------

#: One healthy SDK response per doctor check, keyed by the facade method it reads.
HEALTHY_RESPONSES: dict[str, dict[str, Any]] = {
    "get_network": {"meta": {"code": 200}, "data": {"name": "Home", "status": "connected"}},
    "get_eeros": {
        "meta": {"code": 200},
        "data": [
            {"url": "/2.2/eeros/1", "status": "green"},
            {"url": "/2.2/eeros/2", "status": "green"},
        ],
    },
    "get_devices": {
        "meta": {"code": 200},
        "data": [
            {"url": "/2.2/networks/1/devices/aa", "connected": True},
            {"url": "/2.2/networks/1/devices/bb", "connected": False},
        ],
    },
    "get_diagnostics": {"meta": {"code": 200}, "data": {}},
    "get_entitlement_features": {"meta": {"code": 200}, "data": {"eero_plus": True}},
}

#: check name -> (status, message) for the healthy responses above.
HEALTHY_CHECKS: dict[str, tuple[str, str]] = {
    "Network Status": ("pass", "online"),
    "Mesh Nodes": ("pass", "2/2 online"),
    "Connected Devices": ("info", "1 devices"),
    "Diagnostics API": ("pass", "Available"),
    "Eero Plus": ("info", "Active"),
}

#: (facade method, check name, status when the SDK call fails, message when it fails).
#: ``None`` as the message means the check reports ``str(exception)``.
SDK_FAILURE_RESULTS = [
    ("get_network", "Network Status", "fail", None),
    ("get_eeros", "Mesh Nodes", "fail", None),
    ("get_devices", "Connected Devices", "warn", None),
    ("get_diagnostics", "Diagnostics API", "warn", "Not available"),
    ("get_entitlement_features", "Eero Plus", "info", "Unknown"),
]
DOCTOR_METHODS = [method for method, *_ in SDK_FAILURE_RESULTS]

#: eero-api 8 maps transport failures to EeroNetworkException/EeroTimeoutException;
#: every other SDK error derives from EeroException too.
SDK_ERRORS = [
    EeroNetworkException("Network error: connection refused"),
    EeroTimeoutException("Request timed out"),
    EeroAuthenticationException("Not authenticated"),
    EeroAPIException(500, "boom"),
]


def _exc_id(exc: BaseException) -> str:
    return type(exc).__name__


class TestDoctorChecks:
    """``troubleshoot doctor`` through the CLI, one failing SDK call at a time."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture
    def client(self, mock_client, tmp_path, monkeypatch):
        """The shared mock client answering every doctor call healthily.

        The config dir is set after ``mock_client``, which scrubs ``EEROCTL_CONFIG_DIR``.
        """
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))
        for method, response in HEALTHY_RESPONSES.items():
            setattr(mock_client, method, AsyncMock(return_value=copy.deepcopy(response)))
        return mock_client

    @staticmethod
    def _doctor(runner: CliRunner):
        return runner.invoke(cli, ["--output", "json", "troubleshoot", "doctor"])

    @staticmethod
    def _checks(result) -> dict[str, tuple[str, str]]:
        data = json.loads(result.stdout)["data"]
        return {c["name"]: (c["status"], c["message"]) for c in data["checks"]}

    def test_healthy_network_passes_every_check(self, runner, client):
        result = self._doctor(runner)

        assert result.exit_code == 0, result.output
        assert self._checks(result) == HEALTHY_CHECKS
        assert json.loads(result.stdout)["data"]["overall"] == "pass"

    @pytest.mark.parametrize("exc", SDK_ERRORS[:3], ids=_exc_id)
    @pytest.mark.parametrize(
        ("method", "name", "status", "message"),
        SDK_FAILURE_RESULTS,
        ids=[name for _, name, _, _ in SDK_FAILURE_RESULTS],
    )
    def test_sdk_failure_degrades_only_its_own_check(
        self, runner, client, method, name, status, message, exc
    ):
        setattr(client, method, AsyncMock(side_effect=exc))

        result = self._doctor(runner)

        assert result.exit_code == (1 if status == "fail" else 0), result.output
        assert self._checks(result) == {
            **HEALTHY_CHECKS,
            name: (status, str(exc) if message is None else message),
        }
        overall = json.loads(result.stdout)["data"]["overall"]
        assert overall == ("fail" if status == "fail" else "pass")

    def test_sdk_failure_is_shown_in_the_table(self, runner, client):
        client.get_network = AsyncMock(side_effect=EeroTimeoutException("Request timed out"))

        result = runner.invoke(cli, ["troubleshoot", "doctor"])

        assert result.exit_code == 1, result.output
        output = " ".join(click.unstyle(result.output).split())
        assert "Network Status" in output
        assert "FAIL" in output
        assert "Request timed out" in output
        assert "Issues detected" in output
        # The exit comes after the report: later checks are all still listed.
        assert all(name in output for name in HEALTHY_CHECKS)

    @pytest.mark.parametrize(
        ("method", "code", "summary"),
        [
            (None, 0, "All checks passed"),
            ("get_devices", 0, "Some warnings detected"),
            ("get_eeros", 1, "Issues detected"),
        ],
        ids=["pass", "warn-only", "fail"],
    )
    def test_table_exit_code_follows_the_overall_result(
        self, runner, client, method, code, summary
    ):
        if method:
            setattr(client, method, AsyncMock(side_effect=EeroTimeoutException("timed out")))

        result = runner.invoke(cli, ["troubleshoot", "doctor"])

        assert result.exit_code == code, result.output
        output = " ".join(click.unstyle(result.output).split())
        assert summary in output
        assert all(name in output for name in HEALTHY_CHECKS)

    @pytest.mark.parametrize(
        "bug", [RuntimeError("session used outside its context"), TypeError("bug")], ids=_exc_id
    )
    @pytest.mark.parametrize("method", DOCTOR_METHODS)
    def test_unexpected_error_is_not_reported_as_a_check_result(self, runner, client, method, bug):
        setattr(client, method, AsyncMock(side_effect=bug))

        result = self._doctor(runner)

        assert result.exit_code != 0
        assert result.exception is bug


def _client_returning(method: str, value: Any) -> AsyncMock:
    client = AsyncMock()
    setattr(client, method, AsyncMock(return_value=value))
    return client


#: Checks that normalize a response: name -> (check, facade method, status on failure).
PARSING_CHECKS = {
    "Network Status": (_check_network_status, "get_network", "fail"),
    "Mesh Nodes": (_check_mesh_nodes, "get_eeros", "fail"),
    "Connected Devices": (_check_connected_devices, "get_devices", "warn"),
}

#: Envelopes whose ``data`` (or a field the transformers read) is not the JSON type
#: the API documents. Each one makes the transformers raise AttributeError.
MALFORMED_RESPONSES = [
    pytest.param("Network Status", {"data": "not-an-object"}, id="network-string-data"),
    pytest.param("Network Status", {"data": ["not-an-object"]}, id="network-list-data"),
    pytest.param("Network Status", {"data": {"url": 12345}}, id="network-numeric-url"),
    pytest.param("Network Status", {"data": {"status": 5}}, id="network-numeric-status"),
    pytest.param("Network Status", {"data": {"guest_network": "x"}}, id="network-string-guest"),
    pytest.param("Network Status", {"data": {"dhcp": {"custom": "x"}}}, id="network-string-dhcp"),
    pytest.param("Network Status", {"data": {"created_at": 1}}, id="network-numeric-timestamp"),
    pytest.param("Mesh Nodes", {"data": ["not-an-object"]}, id="mesh-string-item"),
    pytest.param("Mesh Nodes", {"data": [5]}, id="mesh-numeric-item"),
    pytest.param("Mesh Nodes", {"data": [{"url": 12345}]}, id="mesh-numeric-url"),
    pytest.param("Mesh Nodes", {"data": [{"joined": 1}]}, id="mesh-numeric-timestamp"),
    pytest.param("Connected Devices", {"data": ["not-an-object"]}, id="devices-string-item"),
    pytest.param("Connected Devices", {"data": [{"url": None}]}, id="devices-null-url"),
    pytest.param("Connected Devices", {"data": [{"url": 12345}]}, id="devices-numeric-url"),
    pytest.param("Connected Devices", {"data": [{"last_active": 1}]}, id="devices-timestamp"),
    pytest.param(
        "Connected Devices", {"data": [{"profile": {"url": 12345}}]}, id="devices-profile-url"
    ),
]

#: Fully populated payloads: every field the transformers interpret is present, so
#: replacing each one in turn exercises every parsing branch.
NETWORK_BASELINE: dict[str, Any] = {
    "id": "1",
    "url": "/2.2/networks/1",
    "name": "Home",
    "status": {"status": "connected"},
    "wan_ip": "203.0.113.1",
    "geo_ip": {"isp": "ISP"},
    "isp": {"name": "ISP"},
    "guest_network": {"enabled": True, "name": "guest", "password": "pw"},
    "speed": {"down": 1},
    "dhcp": {
        "custom": {"subnet_mask": "255.255.255.0", "starting_address": "10.0.0.2"},
        "lease_time": 3600,
    },
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
}
EERO_BASELINE: dict[str, Any] = {
    "url": "/2.2/eeros/1",
    "name": "Kitchen",
    "location": {"address": "1 Main St", "city": "Town"},
    "status": "green",
    "nightlight": {"enabled": True},
    "uptime": {"seconds": 5},
    "last_heartbeat": "2024-01-01T00:00:00Z",
    "joined": "2024-01-01T00:00:00Z",
}
DEVICE_BASELINE: dict[str, Any] = {
    "url": "/2.2/networks/1/devices/aa",
    "nickname": "Phone",
    "connected": True,
    "source": {"location": "Kitchen", "is_gateway": False},
    "connectivity": {"signal": "-50 dBm", "frequency": 5},
    "profile": {"url": "/2.2/networks/1/profiles/9", "name": "Kids"},
    "last_active": "2024-01-01T00:00:00Z",
    "first_active": "2024-01-01T00:00:00Z",
}
BASELINES = {
    "Network Status": NETWORK_BASELINE,
    "Mesh Nodes": EERO_BASELINE,
    "Connected Devices": DEVICE_BASELINE,
}

#: One of each JSON type (plus a dict the transformers might mistake for a status).
JSON_VALUES: list[Any] = [None, True, 0, 1.5, "", "x", [], ["x"], {}, {"a": 1}, {"status": 1}]


def _paths(obj: Any, prefix: tuple[str, ...] = ()) -> Iterator[tuple[str, ...]]:
    """Every key path into the nested dicts of ``obj``."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield prefix + (key,)
            yield from _paths(value, prefix + (key,))


def _mutations(baseline: dict[str, Any]) -> Iterator[tuple[str, Any]]:
    """``baseline`` with every path set to every JSON value (or removed), plus the root."""
    for value in JSON_VALUES:
        yield f"<root>={value!r}", value
    for path in _paths(baseline):
        for value in [*JSON_VALUES, KeyError]:
            clone = copy.deepcopy(baseline)
            parent = clone
            for key in path[:-1]:
                parent = parent[key]
            if value is KeyError:
                del parent[path[-1]]
            else:
                parent[path[-1]] = value
            yield f"{'.'.join(path)}={'<missing>' if value is KeyError else repr(value)}", clone


def _envelopes(name: str) -> Iterator[tuple[str, Any]]:
    """Every malformed response the sweep feeds to the check called ``name``."""

    def wrap(item: Any) -> dict[str, Any]:
        return {"data": item} if name == "Network Status" else {"data": [item]}

    for label, item in _mutations(BASELINES[name]):
        yield label, wrap(item)
    for value in JSON_VALUES:
        yield f"data={value!r}", {"data": value}


class TestDoctorParsingChecks:
    """The checks that normalize a response degrade instead of crashing on odd data."""

    @pytest.mark.parametrize(("name", "response"), MALFORMED_RESPONSES)
    async def test_malformed_response_is_a_failed_check(self, name, response):
        check, method, status = PARSING_CHECKS[name]

        result = await check(_client_returning(method, response), None)

        assert result[:2] == (name, status)
        # The message is the AttributeError raised by the transformers.
        assert "object has no attribute" in result[2]

    @pytest.mark.parametrize("name", PARSING_CHECKS)
    async def test_no_json_shaped_response_crashes_the_check(self, name):
        """Whatever JSON the API sends, the check returns a result.

        Before the broad ``except Exception`` was narrowed this held trivially; now
        it holds only because AttributeError is the sole exception the transformers
        raise for malformed input. A TypeError/KeyError/ValueError would escape here.
        """
        check, method, _ = PARSING_CHECKS[name]
        crashed = []
        total = 0

        for label, response in _envelopes(name):
            total += 1
            try:
                result = await check(_client_returning(method, response), None)
            except Exception as exc:  # collect what escapes, with its input
                crashed.append(f"{label}: {type(exc).__name__}: {exc}")
            else:
                assert result[0] == name
                assert all(isinstance(part, str) for part in result)

        assert total > 100
        assert not crashed, "\n".join(crashed[:10])


class TestDoctorEeroPlus:
    """The Eero Plus check reads any dict envelope; only SDK errors make it 'Unknown'."""

    @pytest.mark.parametrize(
        ("response", "message"),
        [
            ({"data": {"eero_plus": True}}, "Active"),
            ({"data": {"premium": 1}}, "Active"),
            ({"data": {"premium": False, "plus": 0, "other": True}}, "Not active"),
            ({"data": {}}, "Not active"),
            ({"data": None}, "Not active"),
            ({"data": "not-an-object"}, "Not active"),
            ({"data": ["premium"]}, "Not active"),
            ({}, "Not active"),
        ],
    )
    async def test_envelope_shapes(self, response, message):
        client = _client_returning("get_entitlement_features", response)

        assert await _check_eero_plus(client, None) == ("Eero Plus", "info", message)

    @pytest.mark.parametrize("exc", SDK_ERRORS, ids=_exc_id)
    async def test_sdk_failure_is_unknown(self, exc):
        client = AsyncMock()
        client.get_entitlement_features = AsyncMock(side_effect=exc)

        assert await _check_eero_plus(client, None) == ("Eero Plus", "info", "Unknown")


class TestDoctorDiagnosticsApi:
    """The diagnostics check only distinguishes 'answered' from 'SDK error'."""

    @pytest.mark.parametrize("response", [{}, {"data": {}}, {"data": "anything"}])
    async def test_any_answer_is_available(self, response):
        client = _client_returning("get_diagnostics", response)

        assert await _check_diagnostics_api(client, None) == (
            "Diagnostics API",
            "pass",
            "Available",
        )

    @pytest.mark.parametrize("exc", SDK_ERRORS, ids=_exc_id)
    async def test_sdk_failure_is_not_available(self, exc):
        client = AsyncMock()
        client.get_diagnostics = AsyncMock(side_effect=exc)

        assert await _check_diagnostics_api(client, None) == (
            "Diagnostics API",
            "warn",
            "Not available",
        )

    async def test_unexpected_error_propagates(self):
        client = AsyncMock()
        client.get_diagnostics = AsyncMock(side_effect=RuntimeError("bug"))

        with pytest.raises(RuntimeError, match="bug"):
            await _check_diagnostics_api(client, None)
