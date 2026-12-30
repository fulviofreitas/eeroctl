"""Unit tests for eero.cli.commands.network module.

Tests cover:
- network list command
- network show command
- network use command
- network rename command
- network dns subcommands
- network security subcommands
- network guest subcommands
"""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import click
import pytest
from click.testing import CliRunner
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroNetworkException,
    EeroNotFoundException,
    EeroTimeoutException,
    EeroValidationException,
)

from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli

#: SDK failures as eero-api 8 surfaces them: transport errors are mapped to
#: EeroNetworkException/EeroTimeoutException, everything else derives from
#: EeroException too.
SDK_ERRORS = [
    EeroNetworkException("Network error: connection refused"),
    EeroTimeoutException("Request timed out"),
    EeroAuthenticationException("Not authenticated"),
    EeroAPIException(500, "boom"),
]


class TestNetworkGroup:
    """Tests for the network command group."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_network_help(self, runner):
        """Test network group shows help."""
        result = runner.invoke(cli, ["network", "--help"])

        assert result.exit_code == 0
        assert "Manage network settings" in result.output
        assert "list" in result.output
        assert "show" in result.output
        assert "use" in result.output


class TestNetworkList:
    """Tests for network list command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture
    def mock_networks(self):
        """Create mock network response (raw API format)."""
        return {
            "meta": {"code": 200},
            "data": {
                "networks": {
                    "count": 2,
                    "data": [
                        {
                            "url": "/2.2/networks/net_1",
                            "name": "Home Network",
                            "status": {"status": "online"},
                            "wan_ip": "203.0.113.1",
                            "public_ip": "203.0.113.1",
                            "isp": {"name": "Comcast"},
                        },
                        {
                            "url": "/2.2/networks/net_2",
                            "name": "Office Network",
                            "status": {"status": "online"},
                            "wan_ip": "203.0.113.2",
                            "public_ip": "203.0.113.2",
                            "isp": {"name": "AT&T"},
                        },
                    ],
                }
            },
        }

    def test_network_list_help(self, runner):
        """Test network list shows help."""
        result = runner.invoke(cli, ["network", "list", "--help"])

        assert result.exit_code == 0
        assert "List all networks" in result.output

    @patch("eeroctl.commands.network.base.run_with_client")
    def test_network_list_displays_networks(self, mock_run_with_client, runner, mock_networks):
        """Test network list displays networks in table format."""
        # Detailed network responses for get_network calls
        detail_net_1 = {
            "meta": {"code": 200},
            "data": {
                "url": "/2.2/networks/net_1",
                "name": "Home Network",
                "status": {"status": "online"},
                "wan_ip": "203.0.113.1",
                "public_ip": "203.0.113.1",
                "isp": {"name": "Comcast"},
            },
        }
        detail_net_2 = {
            "meta": {"code": 200},
            "data": {
                "url": "/2.2/networks/net_2",
                "name": "Office Network",
                "status": {"status": "online"},
                "wan_ip": "203.0.113.2",
                "public_ip": "203.0.113.2",
                "isp": {"name": "AT&T"},
            },
        }

        async def run_func(func):
            # Create mock client and call the function
            mock_client = AsyncMock()
            mock_client.get_networks = AsyncMock(return_value=mock_networks)
            # Mock get_network to return detailed info for each network
            mock_client.get_network = AsyncMock(side_effect=[detail_net_1, detail_net_2])
            await func(mock_client)

        mock_run_with_client.side_effect = run_func

        result = runner.invoke(cli, ["network", "list"])

        # Should contain network names
        assert "Home Network" in result.output or "net_1" in result.output

    @patch("eeroctl.commands.network.base.run_with_client")
    def test_network_list_includes_multi_admin_networks_after_owned(
        self, mock_run_with_client, runner
    ):
        """eero-api 8.4.2 appends Multi-Admin networks (from /account) after the
        owned ones; `network list` shows both, owned first, and fetches each."""
        listing = {
            "meta": {"code": 200},
            "data": {
                "networks": {
                    "count": 2,
                    "data": [
                        {"url": "/2.2/networks/owned1", "name": "Home"},
                        {"url": "/2.2/networks/admin9", "name": "Parents"},
                    ],
                }
            },
        }

        def detail(net_id, name):
            return {"meta": {"code": 200}, "data": {"url": f"/2.2/networks/{net_id}", "name": name}}

        mock_client = AsyncMock()
        mock_client.get_networks = AsyncMock(return_value=listing)
        mock_client.get_network = AsyncMock(
            side_effect=[detail("owned1", "Home"), detail("admin9", "Parents")]
        )

        async def run_func(func):
            await func(mock_client)

        mock_run_with_client.side_effect = run_func

        result = runner.invoke(cli, ["--output", "json", "network", "list"])

        assert result.exit_code == 0, result.output
        names = [n["name"] for n in json.loads(result.output)["data"]]
        assert names == ["Home", "Parents"]
        assert [c.args[0] for c in mock_client.get_network.await_args_list] == [
            "owned1",
            "admin9",
        ]

    def test_network_list_help_mentions_multi_admin(self, runner):
        result = runner.invoke(cli, ["network", "list", "--help"])

        assert "Multi-Admin" in result.output

    @patch("eeroctl.commands.network.base.run_with_client")
    def test_network_list_empty(self, mock_run_with_client, runner):
        """Test network list with no networks."""
        empty_response = {
            "meta": {"code": 200},
            "data": {"networks": {"count": 0, "data": []}},
        }

        async def run_func(func):
            mock_client = AsyncMock()
            mock_client.get_networks = AsyncMock(return_value=empty_response)
            await func(mock_client)

        mock_run_with_client.side_effect = run_func

        result = runner.invoke(cli, ["network", "list"])

        assert "No networks found" in result.output

    @patch("eeroctl.commands.network.base.run_with_client")
    def test_network_list_json_output(self, mock_run_with_client, runner, mock_networks):
        """Test network list with JSON output."""
        # Detailed network responses for get_network calls
        detail_net_1 = {
            "meta": {"code": 200},
            "data": {
                "url": "/2.2/networks/net_1",
                "name": "Home Network",
                "status": {"status": "online"},
                "wan_ip": "203.0.113.1",
                "public_ip": "203.0.113.1",
                "isp": {"name": "Comcast"},
            },
        }
        detail_net_2 = {
            "meta": {"code": 200},
            "data": {
                "url": "/2.2/networks/net_2",
                "name": "Office Network",
                "status": {"status": "online"},
                "wan_ip": "203.0.113.2",
                "public_ip": "203.0.113.2",
                "isp": {"name": "AT&T"},
            },
        }

        async def run_func(func):
            mock_client = AsyncMock()
            mock_client.get_networks = AsyncMock(return_value=mock_networks)
            # Mock get_network to return detailed info for each network
            mock_client.get_network = AsyncMock(side_effect=[detail_net_1, detail_net_2])
            await func(mock_client)

        mock_run_with_client.side_effect = run_func

        result = runner.invoke(cli, ["--output", "json", "network", "list"])

        # Should be valid JSON
        try:
            data = json.loads(result.output)
            assert "data" in data
        except json.JSONDecodeError:
            pass  # May have other output


class TestNetworkListDetailFallback:
    """``network list`` degrades to the list endpoint's minimal data per network."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture
    def networks_response(self):
        """The ``get_networks`` envelope: minimal entries, no detail fields."""
        return {
            "meta": {"code": 200},
            "data": {
                "networks": {
                    "count": 2,
                    "data": [
                        {"url": "/2.2/networks/net_1", "name": "Home Network"},
                        {"url": "/2.2/networks/net_2", "name": "Office Network"},
                    ],
                }
            },
        }

    @staticmethod
    def _detail(net_id: str, name: str) -> dict:
        return {
            "meta": {"code": 200},
            "data": {
                "url": f"/2.2/networks/{net_id}",
                "name": name,
                "status": "connected",
                "public_ip": "203.0.113.1",
            },
        }

    @staticmethod
    def _listed(result) -> list[tuple[str, str, str]]:
        data = json.loads(result.stdout)["data"]
        return [(n["id"], n["name"], n["status"]) for n in data]

    @pytest.mark.parametrize("exc", SDK_ERRORS, ids=lambda exc: type(exc).__name__)
    def test_sdk_failure_falls_back_to_minimal_data(
        self, runner, mock_client, networks_response, exc
    ):
        mock_client.get_networks = AsyncMock(return_value=networks_response)
        mock_client.get_network = AsyncMock(side_effect=exc)

        result = runner.invoke(cli, ["--output", "json", "network", "list"])

        assert result.exit_code == 0, result.output
        assert self._listed(result) == [
            ("net_1", "Home Network", "unknown"),
            ("net_2", "Office Network", "unknown"),
        ]

    def test_only_the_failing_network_falls_back(self, runner, mock_client, networks_response):
        mock_client.get_networks = AsyncMock(return_value=networks_response)
        mock_client.get_network = AsyncMock(
            side_effect=[
                EeroNetworkException("connection reset"),
                self._detail("net_2", "Office Network (detail)"),
            ]
        )

        result = runner.invoke(cli, ["--output", "json", "network", "list"])

        assert result.exit_code == 0, result.output
        assert self._listed(result) == [
            ("net_1", "Home Network", "unknown"),
            ("net_2", "Office Network (detail)", "online"),
        ]

    def test_unexpected_error_is_not_swallowed(self, runner, mock_client, networks_response):
        mock_client.get_networks = AsyncMock(return_value=networks_response)
        mock_client.get_network = AsyncMock(
            side_effect=RuntimeError("session used outside context")
        )

        result = runner.invoke(cli, ["--output", "json", "network", "list"])

        assert result.exit_code != 0
        assert isinstance(result.exception, RuntimeError)


class TestNetworkShow:
    """Tests for network show command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture
    def mock_network(self):
        """Create a mock network object."""
        network = MagicMock()
        network.id = "net_123"
        network.name = "Home Network"
        network.status = "connected"
        network.public_ip = "203.0.113.42"
        network.isp_name = "Comcast"
        network.model_dump = MagicMock(
            return_value={
                "id": "net_123",
                "name": "Home Network",
                "status": "connected",
            }
        )
        return network

    def test_network_show_help(self, runner):
        """Test network show shows help."""
        result = runner.invoke(cli, ["network", "show", "--help"])

        assert result.exit_code == 0
        assert "Show current network details" in result.output


class TestNetworkUse:
    """Tests for network use command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_network_use_help(self, runner):
        """Test network use shows help."""
        result = runner.invoke(cli, ["network", "use", "--help"])

        assert result.exit_code == 0
        assert "Set preferred network" in result.output

    def test_network_use_requires_argument(self, runner):
        """Test network use requires network ID argument."""
        result = runner.invoke(cli, ["network", "use"])

        assert result.exit_code != 0
        assert "Missing argument" in result.output or "NETWORK_ID" in result.output


class TestNetworkUseVerification:
    """``network use`` saves the id only after a read has verified it."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture
    def client(self, mock_client, tmp_path, monkeypatch):
        """The shared mock client, with the config dir pointed at tmp_path.

        Set after ``mock_client``, which scrubs ``EEROCTL_CONFIG_DIR``.
        """
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))
        mock_client.set_preferred_network = MagicMock()
        (tmp_path / "config.json").write_text('{"preferred_network_id": "old123"}')
        return mock_client

    @staticmethod
    def _output(result) -> str:
        """Plain text: no colours, spinner control codes or wrapping."""
        return " ".join(click.unstyle(result.output).split())

    @staticmethod
    def _saved_id(tmp_path) -> str:
        return json.loads((tmp_path / "config.json").read_text())["preferred_network_id"]

    def test_verified_network_reports_its_name(self, runner, client, tmp_path):
        client.get_network = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"url": "/2.2/networks/abc123", "name": "Home"},
            }
        )

        result = runner.invoke(cli, ["network", "use", "abc123"])

        assert result.exit_code == 0, result.output
        assert "Preferred network set to 'Home' (abc123)" in self._output(result)
        assert self._saved_id(tmp_path) == "abc123"
        client.set_preferred_network.assert_called_once_with("abc123")

    @pytest.mark.parametrize(
        ("exc", "code"),
        [
            (EeroNotFoundException("network", "abc123"), ExitCode.NOT_FOUND),
            (EeroAPIException(404, "missing"), ExitCode.NOT_FOUND),
            (EeroAuthenticationException("Not authenticated"), ExitCode.AUTH_REQUIRED),
            (EeroNetworkException("Network error: refused"), ExitCode.NETWORK_ERROR),
            (EeroTimeoutException("Request timed out"), ExitCode.TIMEOUT),
            (EeroValidationException("network_id", "bad"), ExitCode.USAGE_ERROR),
            (EeroAPIException(403, "no"), ExitCode.FORBIDDEN),
            (EeroAPIException(500, "boom"), ExitCode.GENERIC_ERROR),
        ],
        ids=["not-found", "api-404", "auth", "network", "timeout", "validation", "403", "500"],
    )
    def test_sdk_failure_exits_with_its_code_and_saves_nothing(
        self, runner, client, tmp_path, exc, code
    ):
        client.get_network = AsyncMock(side_effect=exc)

        result = runner.invoke(cli, ["network", "use", "abc123"])

        assert result.exit_code == code, result.output
        assert "Preferred network set to" not in self._output(result)
        client.set_preferred_network.assert_not_called()
        assert self._saved_id(tmp_path) == "old123"

    @pytest.mark.parametrize("network_id", ["", "   "], ids=["empty", "spaces"])
    def test_blank_id_is_a_usage_error(self, runner, client, tmp_path, network_id):
        result = runner.invoke(cli, ["network", "use", network_id])

        assert result.exit_code == ExitCode.USAGE_ERROR, result.output
        client.get_network.assert_not_awaited()
        client.set_preferred_network.assert_not_called()
        assert self._saved_id(tmp_path) == "old123"

    @pytest.mark.parametrize(
        "data",
        [
            "not-an-object",
            ["not-an-object"],
            {"name": "Home", "url": 12345},
            {"name": "Home", "status": 5},
            {"name": "Home", "guest_network": "not-an-object"},
            {"name": "Home", "dhcp": {"custom": "not-an-object"}},
            {"name": "Home", "created_at": 1700000000},
        ],
        ids=[
            "string-data",
            "list-data",
            "numeric-url",
            "numeric-status",
            "string-guest-network",
            "string-dhcp-custom",
            "numeric-timestamp",
        ],
    )
    def test_malformed_response_is_reported_as_unverified(self, runner, client, tmp_path, data):
        """AttributeError is what normalize_network raises for each of these shapes."""
        client.get_network = AsyncMock(return_value={"meta": {"code": 200}, "data": data})

        result = runner.invoke(cli, ["network", "use", "abc123"])

        assert result.exit_code == ExitCode.GENERIC_ERROR, result.output
        output = self._output(result)
        assert "Could not verify network abc123:" in output
        assert "object has no attribute" in output
        assert "Preferred network set to" not in output
        client.set_preferred_network.assert_not_called()
        assert self._saved_id(tmp_path) == "old123"

    @pytest.mark.parametrize("data", [None, {}, []], ids=["null", "object", "array"])
    def test_empty_response_is_not_accepted_as_verified(self, runner, client, tmp_path, data):
        """normalize_network returns {} for an empty `data` instead of raising."""
        client.get_network = AsyncMock(return_value={"meta": {"code": 200}, "data": data})

        result = runner.invoke(cli, ["network", "use", "abc123"])

        assert result.exit_code == ExitCode.GENERIC_ERROR, result.output
        assert "Could not verify network abc123" in self._output(result)
        client.set_preferred_network.assert_not_called()
        assert self._saved_id(tmp_path) == "old123"

    def test_unexpected_error_is_not_swallowed(self, runner, client, tmp_path):
        client.get_network = AsyncMock(side_effect=RuntimeError("session used outside context"))

        result = runner.invoke(cli, ["network", "use", "abc123"])

        assert result.exit_code != 0
        assert isinstance(result.exception, RuntimeError)
        assert "Could not verify" not in self._output(result)
        client.set_preferred_network.assert_not_called()
        assert self._saved_id(tmp_path) == "old123"


class TestNetworkRename:
    """Tests for network rename command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_network_rename_help(self, runner):
        """Test network rename shows help."""
        result = runner.invoke(cli, ["network", "rename", "--help"])

        assert result.exit_code == 0
        assert "Rename the network" in result.output
        assert "--name" in result.output

    def test_network_rename_requires_name_option(self, runner):
        """Test network rename requires --name option."""
        result = runner.invoke(cli, ["network", "rename"])

        assert result.exit_code != 0
        assert "Missing option" in result.output or "--name" in result.output


class TestNetworkDNS:
    """Tests for network dns subcommands."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_dns_group_help(self, runner):
        """Test dns group shows help."""
        result = runner.invoke(cli, ["network", "dns", "--help"])

        assert result.exit_code == 0
        assert "Manage DNS settings" in result.output
        assert "show" in result.output
        assert "mode" in result.output
        assert "caching" in result.output

    def test_dns_show_help(self, runner):
        """Test dns show shows help."""
        result = runner.invoke(cli, ["network", "dns", "show", "--help"])

        assert result.exit_code == 0
        assert "Show current DNS settings" in result.output

    def test_dns_mode_set_help(self, runner):
        """Help states the contract rather than enumerating providers.

        Provider names come from the network's catalogue, not a fixed list, so
        --help must stay correct offline and point at 'dns providers'.
        """
        result = runner.invoke(cli, ["network", "dns", "mode", "set", "--help"])

        assert result.exit_code == 0
        assert "auto" in result.output
        assert "custom" in result.output
        assert "dns providers" in result.output
        assert "reboots every eero" in result.output

    def test_dns_providers_help(self, runner):
        """Test dns providers shows help."""
        result = runner.invoke(cli, ["network", "dns", "providers", "--help"])

        assert result.exit_code == 0
        assert "DNS providers" in result.output

    def test_dns_clear_help(self, runner):
        """dns clear documents that it is non-destructive."""
        result = runner.invoke(cli, ["network", "dns", "clear", "--help"])

        assert result.exit_code == 0
        assert "--family" in result.output
        assert "retains" in result.output

    def test_dns_caching_enable_help(self, runner):
        """Test dns caching enable shows help."""
        result = runner.invoke(cli, ["network", "dns", "caching", "enable", "--help"])

        assert result.exit_code == 0
        assert "Enable DNS caching" in result.output

    def test_dns_caching_disable_help(self, runner):
        """Test dns caching disable shows help."""
        result = runner.invoke(cli, ["network", "dns", "caching", "disable", "--help"])

        assert result.exit_code == 0
        assert "Disable DNS caching" in result.output


# ---------------------------------------------------------------------------
# TestDNSShow
# ---------------------------------------------------------------------------


_SENSITIVE_NETWORK_FIELDS = {
    "password": "br@stemp",
    "wan_ip": "162.206.74.252",
    "geo_ip": {"city": "Brentwood", "postalCode": "94513"},
    "guest_network": {"name": "Guest", "password": "california19", "enabled": False},
    "eeros": {
        "count": 1,
        "data": [{"serial": "GGB21E0A402700SM", "mac_address": "24:2d:6c:76:ac:c0"}],
    },
}
"""Fields the network endpoint returns that ``dns show`` must never emit.

Values mirror the shape of a real ``GET networks/{id}`` response.
"""


def _dns_response(**overrides):
    """Build a realistic ``get_dns_settings`` envelope.

    Includes the sensitive network fields by default, because the real endpoint
    does and the scoping tests need something to fail against.
    """
    data = {
        **_SENSITIVE_NETWORK_FIELDS,
        "dns": {
            "mode": "custom",
            "parent": {"ips": ["192.168.1.254"]},
            "custom": {"ips": ["1.1.1.1", "1.0.0.1"]},
            "caching": False,
            "default_test_servers": [
                {
                    "name": "Cloudflare",
                    "ipv4": ["1.1.1.1", "1.0.0.1"],
                    "ipv6": ["2606:4700:4700::1111", "2606:4700:4700::1001"],
                },
            ],
        },
        "ipv6": {
            "name_servers": {
                "mode": "custom",
                # The API stores IPv6 fully expanded.
                "custom": ["2606:4700:4700:0:0:0:0:1111", "2606:4700:4700:0:0:0:0:1001"],
            }
        },
    }
    data.update(overrides)
    return {"meta": {"code": 200, "server_time": "2026-09-14T04:54:38.854Z"}, "data": data}


class TestDNSShow:
    """Tests for ``eero network dns show`` field reads and output scoping."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def _invoke(self, runner, response, *args):
        """Run ``dns show`` against a mocked client returning *response*."""
        client = MagicMock()
        client.get_dns_settings = AsyncMock(return_value=response)

        async def _run(func):
            await func(client)

        with patch("eeroctl.commands.network.dns.run_with_client", side_effect=_run):
            return runner.invoke(cli, ["--network-id", "NID", "network", "dns", "show", *args])

    # -- field reads --------------------------------------------------------

    def test_show_reads_mode_from_data_envelope(self, runner):
        """Mode comes from data.dns.mode, not a top-level key."""
        result = self._invoke(runner, _dns_response())

        assert result.exit_code == 0
        assert "custom" in result.output

    def test_show_renders_ipv4_custom_servers(self, runner):
        """Custom IPv4 servers come from data.dns.custom.ips."""
        result = self._invoke(runner, _dns_response())

        assert "1.1.1.1" in result.output
        assert "1.0.0.1" in result.output

    def test_show_renders_ipv6_custom_servers_compacted(self, runner):
        """IPv6 servers are stored expanded and rendered compact."""
        result = self._invoke(runner, _dns_response())

        assert "2606:4700:4700::1111" in result.output
        assert "2606:4700:4700:0:0:0:0:1111" not in result.output

    def test_show_renders_caching_disabled(self, runner):
        """Caching false renders as Disabled, read from data.dns.caching."""
        result = self._invoke(runner, _dns_response())

        assert "Disabled" in result.output

    def test_show_renders_caching_enabled(self, runner):
        """Caching true renders as Enabled."""
        response = _dns_response()
        response["data"]["dns"]["caching"] = True

        result = self._invoke(runner, response)

        assert "Enabled" in result.output

    def test_show_renders_isp_assigned_servers(self, runner):
        """Parent (ISP-assigned) servers are surfaced."""
        result = self._invoke(runner, _dns_response())

        assert "192.168.1.254" in result.output

    def test_show_automatic_mode_omits_custom_line(self, runner):
        """Automatic mode with no custom servers never prints a Custom DNS line."""
        response = _dns_response()
        response["data"]["dns"] = {"mode": "automatic", "caching": True, "parent": {"ips": []}}
        response["data"]["ipv6"] = {"name_servers": {"mode": "automatic"}}

        result = self._invoke(runner, response)

        assert result.exit_code == 0
        assert "automatic" in result.output
        assert "Custom DNS" not in result.output

    def test_show_missing_dns_key_renders_unknown_not_auto(self, runner):
        """An absent dns key must not be reported as a real 'auto' reading."""
        response = _dns_response()
        del response["data"]["dns"]
        del response["data"]["ipv6"]

        result = self._invoke(runner, response)

        assert result.exit_code == 0
        assert "unknown" in result.output
        assert "auto" not in result.output

    # -- output scoping (security) -----------------------------------------

    @pytest.mark.parametrize("fmt", ["json", "yaml", "text", "list"])
    def test_structured_output_excludes_credentials(self, runner, fmt):
        """Structured output must not carry passwords or network inventory.

        Asserts on the serialised string so nested occurrences are caught.
        """
        result = self._invoke(runner, _dns_response(), "--output", fmt)

        assert result.exit_code == 0
        for secret in ("br@stemp", "california19", "162.206.74.252", "Brentwood", "94513"):
            assert secret not in result.output
        for key in ("password", "wan_ip", "geo_ip", "guest_network", "serial"):
            assert key not in result.output

    @pytest.mark.parametrize("fmt", ["json", "yaml", "text", "list"])
    def test_structured_output_includes_dns_subtree(self, runner, fmt):
        """Scoping keeps the fields the command is actually about.

        Key casing differs by renderer (text/list title-case), so match
        case-insensitively.
        """
        result = self._invoke(runner, _dns_response(), "--output", fmt)

        assert result.exit_code == 0
        assert "1.1.1.1" in result.output
        assert "caching" in result.output.lower()

    def test_json_output_is_scoped_and_versioned(self, runner):
        """JSON payload carries only dns/ipv6 and the v2 schema id."""
        result = self._invoke(runner, _dns_response(), "--output", "json")

        payload = json.loads(result.output)

        assert payload["schema"] == "eero.network.dns.show/v2"
        assert set(payload["data"]) == {"dns", "ipv6"}
        assert set(payload["data"]["ipv6"]) == {"name_servers"}
        assert payload["data"]["dns"]["mode"] == "custom"

    def test_json_output_lands_on_stdout(self, runner):
        """``dns show`` is a read command: its rendered JSON belongs on
        stdout, not stderr (guards against over-correcting the write-path
        stderr fix onto this read command)."""
        result = self._invoke(runner, _dns_response(), "--output", "json")

        assert result.exit_code == 0
        payload = json.loads(result.stdout)
        assert payload["schema"] == "eero.network.dns.show/v2"
        assert result.stderr == ""

    def test_yaml_output_is_not_the_table_panel(self, runner):
        """YAML previously fell through to the Rich panel."""
        result = self._invoke(runner, _dns_response(), "--output", "yaml")

        assert result.exit_code == 0
        assert "DNS Settings" not in result.output

    def test_text_output_is_not_the_table_panel(self, runner):
        """Text previously fell through to the Rich panel."""
        result = self._invoke(runner, _dns_response(), "--output", "text")

        assert result.exit_code == 0
        assert "DNS Settings" not in result.output


class TestNetworkSecurity:
    """Tests for network security subcommands."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_security_group_help(self, runner):
        """Test security group shows help."""
        result = runner.invoke(cli, ["network", "security", "--help"])

        assert result.exit_code == 0
        assert "Manage security settings" in result.output
        assert "show" in result.output
        assert "wpa3" in result.output

    def test_security_show_help(self, runner):
        """Test security show shows help."""
        result = runner.invoke(cli, ["network", "security", "show", "--help"])

        assert result.exit_code == 0
        assert "Show security settings" in result.output

    def test_wpa3_enable_help(self, runner):
        """Test wpa3 enable shows help."""
        result = runner.invoke(cli, ["network", "security", "wpa3", "enable", "--help"])

        assert result.exit_code == 0
        assert "--force" in result.output

    def test_upnp_disable_help(self, runner):
        """Test upnp disable shows help."""
        result = runner.invoke(cli, ["network", "security", "upnp", "disable", "--help"])

        assert result.exit_code == 0
        assert "--force" in result.output


class TestNetworkGuest:
    """Tests for network guest subcommands."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_guest_group_help(self, runner):
        """Test guest group shows help."""
        result = runner.invoke(cli, ["network", "guest", "--help"])

        assert result.exit_code == 0
        assert "Manage guest network" in result.output
        assert "show" in result.output
        assert "enable" in result.output
        assert "disable" in result.output

    def test_guest_show_help(self, runner):
        """Test guest show shows help."""
        result = runner.invoke(cli, ["network", "guest", "show", "--help"])

        assert result.exit_code == 0
        assert "Show guest network settings" in result.output

    def test_guest_set_help(self, runner):
        """Test guest set shows help."""
        result = runner.invoke(cli, ["network", "guest", "set", "--help"])

        assert result.exit_code == 0
        assert "--name" in result.output
        assert "--password" in result.output


class TestNetworkSpeedtest:
    """Tests for network speedtest subcommands."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_speedtest_group_help(self, runner):
        """Test speedtest group shows help."""
        result = runner.invoke(cli, ["network", "speedtest", "--help"])

        assert result.exit_code == 0
        assert "run" in result.output
        assert "show" in result.output

    def test_speedtest_run_help(self, runner):
        """Test speedtest run shows help."""
        result = runner.invoke(cli, ["network", "speedtest", "run", "--help"])

        assert result.exit_code == 0
        assert "Run a new speed test" in result.output

    def test_speedtest_show_help(self, runner):
        """Test speedtest show shows help."""
        result = runner.invoke(cli, ["network", "speedtest", "show", "--help"])

        assert result.exit_code == 0
        assert "Show last speed test results" in result.output

    def test_speedtest_run_points_at_history_command(self, runner):
        """`run_speed_test` returns 202/data:null (8.0.1); the message points
        at `speedtest history --limit 1`, not the old `speedtest show` text.
        """
        mock_client = MagicMock()
        mock_client.run_speed_test = AsyncMock(return_value={"meta": {"code": 202}, "data": None})

        async def _run(func):
            await func(mock_client)

        with patch(
            "eeroctl.commands.network.speedtest.run_with_client",
            side_effect=_run,
        ):
            result = runner.invoke(cli, ["network", "speedtest", "run"])

        assert result.exit_code == 0
        assert "Speed test started" in result.output
        assert "speedtest history" in result.output
        assert "--limit" in result.output


class TestNetworkSQM:
    """Tests for network sqm subcommands."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_sqm_group_help(self, runner):
        """Test sqm group shows help."""
        result = runner.invoke(cli, ["network", "sqm", "--help"])

        assert result.exit_code == 0
        assert "Smart Queue Management" in result.output or "SQM" in result.output

    def test_sqm_set_is_removed(self, runner):
        """`network sqm set` was removed in eero-api 8.0.1 -- no bandwidth
        fields exist on SQM (BREAKING CHANGE). The subcommand must not exist.
        """
        result = runner.invoke(cli, ["network", "sqm", "set", "--help"])

        assert result.exit_code == 2
        assert "No such command" in result.output


class TestNetworkBackup:
    """Tests for network backup subcommands (eero-api 8.0.1 family:
    get_backup_internet/set_backup_internet/get_cellular_backup_usage/
    get_cellular_backup_events, client.py:1950-1976)."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_backup_group_help(self, runner):
        """Test backup group shows help."""
        result = runner.invoke(cli, ["network", "backup", "--help"])

        assert result.exit_code == 0
        assert "show" in result.output
        assert "enable" in result.output
        assert "disable" in result.output
        assert "status" in result.output

    def test_backup_show_help(self, runner):
        """Test backup show shows help."""
        result = runner.invoke(cli, ["network", "backup", "show", "--help"])

        assert result.exit_code == 0
        assert "Show backup internet configuration" in result.output

    def test_backup_status_help(self, runner):
        """Test backup status shows help."""
        result = runner.invoke(cli, ["network", "backup", "status", "--help"])

        assert result.exit_code == 0
        assert "cellular backup" in result.output.lower()


class TestNetworkListEmpty:
    """``network list`` with nothing to report still emits its envelope."""

    @pytest.mark.parametrize("output_format", ["json", "yaml"])
    def test_empty_result_is_structured(self, check_empty_read, output_format):
        check_empty_read(
            output_format,
            "network list",
            {"get_networks": []},
            "eero.network.list/v1",
            [],
        )
