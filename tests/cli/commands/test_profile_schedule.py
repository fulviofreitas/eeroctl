"""Unit tests for `profile schedule set`'s read-first skip and `schedule delete`.

Migration plan §4 phase C row 29. Mocks at the SDK boundary
(`patch("eeroctl.utils.EeroClient", ...)`), not `run_with_client`.
"""

from unittest.mock import AsyncMock, patch

import pytest
from click.testing import CliRunner

from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli

_PROFILES_RESPONSE = {
    "meta": {"code": 200},
    "data": [{"url": "/2.2/networks/net1/profiles/p1", "name": "Kids"}],
}


def _client(**method_return_values) -> AsyncMock:
    client = AsyncMock()
    for name, value in method_return_values.items():
        setattr(client, name, AsyncMock(return_value=value))
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=False)
    return client


class TestScheduleSetReadFirst:
    """`schedule set` now reads the current Bedtime schedule before writing."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    def test_skips_write_when_identical_bedtime_exists(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={
                "meta": {"code": 200},
                "data": [
                    {
                        "url": "/2.2/networks/net1/profiles/p1/schedules/s1",
                        "name": "Bedtime",
                        "start": "21:00",
                        "end": "07:00",
                        "days": ["monday", "tuesday"],
                    }
                ],
            },
            enable_bedtime=None,
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(
                cli,
                [
                    "profile",
                    "schedule",
                    "set",
                    "Kids",
                    "--start",
                    "21:00",
                    "--end",
                    "07:00",
                    "--days",
                    "tuesday,monday",
                ],
                input="y\n",
            )

        assert result.exit_code == 0
        assert "already configured" in result.output.lower()
        mock_client.enable_bedtime.assert_not_called()

    def test_writes_when_bedtime_differs(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": []},
            enable_bedtime={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(
                cli,
                [
                    "profile",
                    "schedule",
                    "set",
                    "Kids",
                    "--start",
                    "21:00",
                    "--end",
                    "07:00",
                    "--force",
                ],
            )

        assert result.exit_code == 0
        mock_client.enable_bedtime.assert_awaited_once()


class TestScheduleDelete:
    """Tests for `profile schedule delete`."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    def test_help(self, runner: CliRunner) -> None:
        result = runner.invoke(cli, ["profile", "schedule", "delete", "--help"])

        assert result.exit_code == 0
        assert "SCHEDULE_ID" in result.output

    def test_profile_not_found(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles={"meta": {"code": 200}, "data": []})

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(
                cli, ["profile", "schedule", "delete", "NoSuchProfile", "s1", "--force"]
            )

        assert result.exit_code == ExitCode.NOT_FOUND

    def test_schedule_not_found(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": []},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, ["profile", "schedule", "delete", "Kids", "s1", "--force"])

        assert result.exit_code == ExitCode.NOT_FOUND
        mock_client.delete_schedule.assert_not_called()

    def test_deletes_by_id_field(self, runner: CliRunner) -> None:
        entry = {
            "id": "s1",
            "url": "/2.2/networks/net1/profiles/p1/schedules/s1",
            "name": "Bedtime",
        }
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [entry]},
            delete_schedule={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, ["profile", "schedule", "delete", "Kids", "s1", "--force"])

        assert result.exit_code == 0
        # Only the schedule's own URL is passed -- never the element dict or
        # a profile envelope (eero-api 8.4.4 refuses non-schedule envelopes).
        mock_client.delete_schedule.assert_awaited_once_with(entry["url"])

    def test_deletes_by_url_tail(self, runner: CliRunner) -> None:
        entry = {
            "url": "/2.2/networks/net1/profiles/p1/schedules/s2",
            "name": "Bedtime",
        }
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [entry]},
            delete_schedule={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, ["profile", "schedule", "delete", "Kids", "s2", "--force"])

        assert result.exit_code == 0
        mock_client.delete_schedule.assert_awaited_once_with(entry["url"])

    def test_refuses_entry_without_a_schedule_url(self, runner: CliRunner) -> None:
        """An element whose `url` is not a schedule path is never sent."""
        entry = {"id": "s1", "url": "/2.2/networks/net1/profiles/p1", "name": "Bedtime"}
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [entry]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, ["profile", "schedule", "delete", "Kids", "s1", "--force"])

        assert result.exit_code == ExitCode.GENERIC_ERROR
        mock_client.delete_schedule.assert_not_called()

    def test_non_interactive_without_force_fails(self, runner: CliRunner) -> None:
        entry = {
            "id": "s1",
            "url": "/2.2/networks/net1/profiles/p1/schedules/s1",
            "name": "Bedtime",
        }
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [entry]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(
                cli, ["--non-interactive", "profile", "schedule", "delete", "Kids", "s1"]
            )

        assert result.exit_code == ExitCode.SAFETY_RAIL
        mock_client.delete_schedule.assert_not_called()


# ---------------------------------------------------------------------------
# eero-api 8.4.4: capitalised days, read via profile, update by merge
# ---------------------------------------------------------------------------

_BEDTIME_URL = "/2.2/networks/net1/profiles/p1/schedules/s1"


def _bedtime(**overrides) -> dict:
    entry = {
        "url": _BEDTIME_URL,
        "name": "Bedtime",
        "enabled": True,
        "days": ["Monday", "Tuesday"],
        "start": "21:00",
        "end": "07:00",
    }
    entry.update(overrides)
    return entry


def _set_args(*extra: str) -> list:
    return ["profile", "schedule", "set", "Kids", "--start", "21:00", "--end", "07:00", *extra]


class TestScheduleSetDays:
    """`--days` is normalised to the capitalised names the API requires."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    @pytest.mark.parametrize(
        ("days", "expected"),
        [
            ("mon,tue", ["Monday", "Tuesday"]),
            ("MONDAY,Tuesday", ["Monday", "Tuesday"]),
            ("sat, SUN ,sat", ["Saturday", "Sunday"]),
        ],
    )
    def test_days_are_sent_capitalised(self, runner: CliRunner, days: str, expected: list) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": []},
            enable_bedtime={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", days, "--force"))

        assert result.exit_code == 0, result.output
        mock_client.enable_bedtime.assert_awaited_once_with("p1", "21:00", "07:00", expected, None)

    @pytest.mark.parametrize("days", ["funday", "mon,,xyz", ",,"])
    def test_invalid_days_are_a_usage_error_before_any_request(
        self, runner: CliRunner, days: str
    ) -> None:
        mock_client = _client(get_profiles=_PROFILES_RESPONSE)

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", days, "--force"))

        assert result.exit_code == ExitCode.USAGE_ERROR
        mock_client.get_profiles.assert_not_called()

    def test_capitalised_existing_bedtime_matches_lowercase_input(self, runner: CliRunner) -> None:
        """The API returns "Monday"; `--days monday` must still compare equal."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime()]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", "tuesday,monday"), input="y\n")

        assert result.exit_code == 0
        assert "already configured" in result.output.lower()
        mock_client.enable_bedtime.assert_not_called()
        mock_client.update_schedule.assert_not_called()

    def test_omitted_days_matches_an_every_day_bedtime(self, runner: CliRunner) -> None:
        all_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(days=all_days)]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args(), input="y\n")

        assert result.exit_code == 0
        assert "already configured" in result.output.lower()


class TestScheduleSetUpdatesExistingBedtime:
    """A differing Bedtime is changed in place, not duplicated."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    def test_updates_existing_bedtime_by_its_own_url(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(start="22:00")]},
            update_schedule={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", "mon,tue", "--force"))

        assert result.exit_code == 0, result.output
        mock_client.update_schedule.assert_awaited_once_with(
            _BEDTIME_URL, start="21:00", end="07:00", days=["Monday", "Tuesday"], enabled=True
        )
        mock_client.enable_bedtime.assert_not_called()

    def test_reenables_a_disabled_bedtime_with_the_same_times(self, runner: CliRunner) -> None:
        """`set` means an active bedtime; a disabled match is still a change."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(enabled=False)]},
            update_schedule={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", "mon,tue"), input="y\n")

        assert result.exit_code == 0, result.output
        assert "already configured" not in result.output.lower()
        mock_client.update_schedule.assert_awaited_once_with(
            _BEDTIME_URL, start="21:00", end="07:00", days=["Monday", "Tuesday"], enabled=True
        )

    def test_refuses_a_bedtime_without_a_schedule_url(self, runner: CliRunner) -> None:
        """Never create a second Bedtime next to one that cannot be addressed."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(url=None, start="22:00")]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--force"))

        assert result.exit_code == ExitCode.GENERIC_ERROR
        mock_client.enable_bedtime.assert_not_called()
        mock_client.update_schedule.assert_not_called()

    def test_update_path_no_longer_shows_the_unverified_note(self, runner: CliRunner) -> None:
        """update_schedule was live-verified on 2026-12-03 (eero-api 8.5.3)."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(start="22:00")]},
            update_schedule={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--days", "mon,tue", "--force"))

        assert result.exit_code == 0
        mock_client.update_schedule.assert_awaited_once()
        assert "has not been verified" not in result.output

    def test_create_path_is_verified_and_prints_no_unverified_note(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": []},
            enable_bedtime={"meta": {"code": 200}, "data": {}},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, _set_args("--force"))

        assert result.exit_code == 0
        assert "has not been verified" not in result.output
        mock_client.enable_bedtime.assert_awaited_once_with("p1", "21:00", "07:00", None, None)


class TestScheduleUpdate:
    """`profile schedule update` -> `update_schedule(<schedule url>, **changes)`."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    def _invoke(self, runner: CliRunner, mock_client, *args: str, **kwargs):
        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            return runner.invoke(cli, ["profile", "schedule", "update", "Kids", *args], **kwargs)

    def test_sends_only_the_given_fields_to_the_schedule_url(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime()]},
            update_schedule={"meta": {"code": 200}, "data": {}},
        )

        result = self._invoke(
            runner, mock_client, "s1", "--start", "20:30", "--days", "sat,SUN", "--disable", "-y"
        )

        assert result.exit_code == 0, result.output
        mock_client.update_schedule.assert_awaited_once_with(
            _BEDTIME_URL, start="20:30", days=["Saturday", "Sunday"], enabled=False
        )

    def test_requires_at_least_one_change(self, runner: CliRunner) -> None:
        mock_client = _client(get_profiles=_PROFILES_RESPONSE)

        result = self._invoke(runner, mock_client, "s1", "-y")

        assert result.exit_code == ExitCode.USAGE_ERROR
        mock_client.get_profiles.assert_not_called()

    def test_skips_when_already_as_requested(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime()]},
        )

        result = self._invoke(runner, mock_client, "s1", "--start", "21:00", input="y\n")

        assert result.exit_code == 0
        assert "already configured" in result.output.lower()
        mock_client.update_schedule.assert_not_called()

    def test_is_a_verified_write(self, runner: CliRunner) -> None:
        """Live-verified on 2026-12-03 (eero-api 8.5.3): no unverified note."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime()]},
            update_schedule={"meta": {"code": 200}, "data": {}},
        )

        result = self._invoke(runner, mock_client, "s1", "--name", "Homework", "-y")

        assert result.exit_code == 0
        assert "has not been verified" not in result.output

    def test_schedule_not_found(self, runner: CliRunner) -> None:
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime()]},
        )

        result = self._invoke(runner, mock_client, "nope", "--name", "x", "-y")

        assert result.exit_code == ExitCode.NOT_FOUND
        mock_client.update_schedule.assert_not_called()

    def test_refuses_entry_without_a_schedule_url(self, runner: CliRunner) -> None:
        """A profile URL in the element must never reach update_schedule."""
        entry = _bedtime(id="s9", url="/2.2/networks/net1/profiles/p1")
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [entry]},
        )

        result = self._invoke(runner, mock_client, "s9", "--name", "x", "-y")

        assert result.exit_code == ExitCode.GENERIC_ERROR
        mock_client.update_schedule.assert_not_called()


class TestScheduleShow:
    @pytest.fixture
    def runner(self) -> CliRunner:
        return CliRunner()

    def test_table_shows_capitalised_days_and_the_schedule_id(self, runner: CliRunner) -> None:
        """8.4.4 elements carry no `id`; show the URL tail users pass to delete/update."""
        mock_client = _client(
            get_profiles=_PROFILES_RESPONSE,
            get_schedules={"meta": {"code": 200}, "data": [_bedtime(days=["tuesday", "Monday"])]},
        )

        with patch("eeroctl.utils.EeroClient", return_value=mock_client):
            result = runner.invoke(cli, ["profile", "schedule", "show", "Kids"])

        assert result.exit_code == 0
        assert "Monday, Tuesday" in result.output
        assert "id s1" in result.output
