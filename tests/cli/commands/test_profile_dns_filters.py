"""Unit tests for `profile dns filters show|set` (eero-api 8.5.0).

`get_profile_dns_policies` / `set_profile_content_filters`. Mocks at the SDK
boundary (`patch("eeroctl.utils.EeroClient", ...)`).
"""

import json
import re
from unittest.mock import AsyncMock, patch

import pytest
from click.testing import CliRunner
from eero.api.dns_policies import PROFILE_CONTENT_FILTER_FLAGS
from eero.exceptions import EeroPremiumRequiredException

from eeroctl.commands.profile import CONTENT_FILTER_FLAGS
from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli
from eeroctl.safety import WriteStatus, get_write_spec

_PROFILES_RESPONSE = {
    "meta": {"code": 200},
    "data": [{"url": "/2.2/networks/net1/profiles/p1", "name": "Kids"}],
}


def _policies(**flags: bool) -> dict:
    return {
        "meta": {"code": 200},
        "data": {
            "dns_policies": {"safe_search_enabled": flags.get("safe_search_enabled", False)},
            "unified_content_filters": {
                "is_content_filters_set": any(flags.values()),
                "dns_policies": {flag: flags.get(flag, False) for flag in CONTENT_FILTER_FLAGS},
            },
        },
    }


def _network(dns_policies_enabled) -> dict:
    premium = {} if dns_policies_enabled is None else {"dns_policies_enabled": dns_policies_enabled}
    # `capable` lives under `capabilities`, not `premium_dns`; it must never be
    # mistaken for the subsystem switch.
    return {
        "meta": {"code": 200},
        "data": {
            "premium_dns": premium,
            "capabilities": {"unified_content_filters": {"capable": True}},
        },
    }


def _client(**method_return_values) -> AsyncMock:
    client = AsyncMock()
    for name, value in method_return_values.items():
        if isinstance(value, BaseException):
            setattr(client, name, AsyncMock(side_effect=value))
        else:
            setattr(client, name, AsyncMock(return_value=value))
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    return client


_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _reads(client: AsyncMock, before: dict, after: dict) -> None:
    """`get_profile_dns_policies` answers *before* on the read, *after* on the read-back."""
    client.get_profile_dns_policies = AsyncMock(side_effect=[before, after])


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def _invoke(runner: CliRunner, mock_client, args: list, **kwargs):
    with patch("eeroctl.utils.EeroClient", return_value=mock_client):
        return runner.invoke(cli, args, **kwargs)


def test_cli_flags_are_exactly_the_sdk_flags() -> None:
    assert set(CONTENT_FILTER_FLAGS) == set(PROFILE_CONTENT_FILTER_FLAGS)


def test_set_is_registered_as_an_unverified_write() -> None:
    assert get_write_spec("profile dns filters set").status == WriteStatus.UNVERIFIED


class TestFiltersShow:
    def test_json_view(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_profile_dns_policies=_policies(block_gaming_content=True),
            get_network=_network(True),
        )

        result = _invoke(
            runner, mock_client, ["--output", "json", "profile", "dns", "filters", "show", "Kids"]
        )

        assert result.exit_code == 0, result.output
        data = json.loads(result.stdout)["data"]
        assert data["profile"] == "Kids"
        assert data["dns_policies_enabled"] is True
        assert data["filters"]["block_gaming_content"] is True
        assert data["filters"]["youtube_restricted"] is False
        assert set(data["filters"]) == set(CONTENT_FILTER_FLAGS)
        mock_client.get_profile_dns_policies.assert_awaited_once_with("p1", None)

    def test_table_states_the_requirement(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_profile_dns_policies=_policies(),
            get_network=_network(True),
        )

        result = _invoke(runner, mock_client, ["profile", "dns", "filters", "show", "Kids"])

        plain = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", result.output)
        assert result.exit_code == 0
        assert "Eero Plus" in plain
        assert "dns_policies_enabled" in plain
        assert "DNS-policy subsystem: enabled" in plain

    def test_warns_when_subsystem_disabled(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_profile_dns_policies=_policies(),
            get_network=_network(False),
        )

        result = _invoke(
            runner, mock_client, ["--output", "json", "profile", "dns", "filters", "show", "Kids"]
        )

        assert result.exit_code == 0
        assert "dns_policies_enabled is false" in result.stderr
        assert json.loads(result.stdout)["data"]["dns_policies_enabled"] is False

    def test_capable_alone_is_not_reported_as_enabled(self, runner: CliRunner) -> None:
        """Only `premium_dns.dns_policies_enabled` counts; `capabilities.*.capable` does not."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_profile_dns_policies=_policies(),
            get_network=_network(None),
        )

        result = _invoke(
            runner, mock_client, ["--output", "json", "profile", "dns", "filters", "show", "Kids"]
        )

        assert json.loads(result.stdout)["data"]["dns_policies_enabled"] is None

    def test_premium_required(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_profile_dns_policies=EeroPremiumRequiredException("premium required"),
            get_network=_network(None),
        )

        result = _invoke(
            runner, mock_client, ["--output", "json", "profile", "dns", "filters", "show", "Kids"]
        )

        assert result.exit_code == ExitCode.PREMIUM_REQUIRED
        # The notice is diagnostic: stderr only, so `--output json` stdout stays parseable.
        assert "requires Eero Plus" in result.stderr
        assert result.stdout == ""

    def test_profile_not_found(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles={"meta": {"code": 200}, "data": []})

        result = _invoke(runner, mock_client, ["profile", "dns", "filters", "show", "Nope"])

        assert result.exit_code == ExitCode.NOT_FOUND


class TestFiltersSet:
    def _set(self, runner: CliRunner, mock_client, *args: str, **kwargs):
        return _invoke(
            runner, mock_client, ["profile", "dns", "filters", "set", "Kids", *args], **kwargs
        )

    def test_sends_only_the_flags_that_differ(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            set_profile_content_filters={"meta": {"code": 200}, "data": {}},
        )
        _reads(
            mock_client,
            _policies(safe_search_enabled=True),
            _policies(safe_search_enabled=True, block_gaming_content=True),
        )

        result = self._set(
            runner,
            mock_client,
            "--enable",
            "safe_search_enabled",
            "--enable",
            "block_gaming_content",
            "--disable",
            "youtube_restricted",
            "-y",
        )

        assert result.exit_code == 0, result.output
        mock_client.set_profile_content_filters.assert_awaited_once_with(
            "p1", {"block_gaming_content": True}, None
        )
        # Read first, then read back after the write.
        assert mock_client.get_profile_dns_policies.await_count == 2

    def test_skips_when_already_as_requested(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            get_profile_dns_policies=_policies(block_gaming_content=True),
        )

        result = self._set(runner, mock_client, "--enable", "block_gaming_content", input="y\n")

        assert result.exit_code == 0
        assert "already configured" in result.output.lower()
        mock_client.set_profile_content_filters.assert_not_called()

    def test_shows_unverified_note_and_requirement(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            set_profile_content_filters={"meta": {"code": 200}, "data": {}},
        )
        _reads(mock_client, _policies(), _policies(block_social_content=True))

        result = self._set(runner, mock_client, "--enable", "block_social_content", "-y")

        assert result.exit_code == 0
        assert "has not been verified" in result.stderr
        assert "Eero Plus" in result.stderr
        assert "dns_policies_enabled" in result.stderr

    def test_warns_when_subsystem_disabled(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(False),
            get_profile_dns_policies=_policies(),
            set_profile_content_filters={"meta": {"code": 200}, "data": {}},
        )

        result = self._set(runner, mock_client, "--enable", "block_social_content", "-y")

        assert "dns_policies_enabled is false" in result.stderr

    @pytest.mark.parametrize(
        ("subsystem", "reason_shown"), [(False, True), (True, False), (None, False)]
    )
    def test_accepted_but_not_applied_fails(
        self, runner: CliRunner, subsystem, reason_shown: bool
    ) -> None:
        """Observed live 2026-12-03: with the subsystem off the API returns 2xx
        and changes nothing. The read-back turns that into exit 6, not success."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(subsystem),
            get_profile_dns_policies=_policies(),  # unchanged before and after
            set_profile_content_filters={"meta": {"code": 200}, "data": {}},
        )

        result = self._set(
            runner,
            mock_client,
            "--enable",
            "block_social_content",
            "--enable",
            "safe_search_enabled",
            "-y",
        )

        assert result.exit_code == ExitCode.CONFLICT
        mock_client.set_profile_content_filters.assert_awaited_once()
        assert mock_client.get_profile_dns_policies.await_count == 2
        message = re.sub(r"\s+", " ", _ANSI.sub("", result.stderr))
        assert "accepted the change but did not apply it" in message
        assert "block_social_content, safe_search_enabled" in message
        assert ("subsystem is off" in message) is reason_shown

    def test_partially_applied_names_only_the_missing_flag(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            set_profile_content_filters={"meta": {"code": 200}, "data": {}},
        )
        _reads(mock_client, _policies(), _policies(block_social_content=True))

        result = self._set(
            runner,
            mock_client,
            "--enable",
            "block_social_content",
            "--enable",
            "safe_search_enabled",
            "-y",
        )

        assert result.exit_code == ExitCode.CONFLICT
        message = re.sub(r"\s+", " ", _ANSI.sub("", result.stderr))
        assert "did not apply it: safe_search_enabled" in message

    def test_unknown_flag_is_a_usage_error(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles=_PROFILES_RESPONSE)

        result = self._set(runner, mock_client, "--enable", "block_malware", "-y")

        assert result.exit_code == ExitCode.USAGE_ERROR
        mock_client.get_profiles.assert_not_called()

    def test_no_flags_is_a_usage_error(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles=_PROFILES_RESPONSE)

        result = self._set(runner, mock_client, "-y")

        assert result.exit_code == ExitCode.USAGE_ERROR

    def test_same_flag_enabled_and_disabled_is_a_usage_error(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles=_PROFILES_RESPONSE)

        result = self._set(
            runner,
            mock_client,
            "--enable",
            "safe_search_enabled",
            "--disable",
            "safe_search_enabled",
        )

        assert result.exit_code == ExitCode.USAGE_ERROR

    def test_non_interactive_without_force_fails(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            get_profile_dns_policies=_policies(),
        )

        result = _invoke(
            runner,
            mock_client,
            [
                "--non-interactive",
                "profile",
                "dns",
                "filters",
                "set",
                "Kids",
                "--enable",
                "block_social_content",
            ],
        )

        assert result.exit_code == ExitCode.SAFETY_RAIL
        mock_client.set_profile_content_filters.assert_not_called()

    def test_premium_required_on_write(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_network=_network(True),
            get_profile_dns_policies=_policies(),
            set_profile_content_filters=EeroPremiumRequiredException("premium required"),
        )

        result = self._set(runner, mock_client, "--enable", "block_social_content", "-y")

        assert result.exit_code == ExitCode.PREMIUM_REQUIRED
        assert "requires Eero Plus" in result.stderr
        assert "requires Eero Plus" not in result.stdout
