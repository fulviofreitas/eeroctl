"""The "requires Eero Plus" notice is diagnostic output: it goes to stderr.

Commands that catch ``EeroPremiumRequiredException`` themselves (instead of
leaving it to the generic handler, which already prints to stderr) used to
print the notice on stdout, so ``--output json`` produced non-JSON stdout.
"""

from unittest.mock import patch

import pytest
from click.testing import CliRunner
from eero.exceptions import EeroPremiumRequiredException

from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli

from .test_events import _mock_client_raising


@pytest.mark.parametrize(
    ("method", "args"),
    [
        ("get_insights", ["activity", "history", "--start", "2026-07-01", "--end", "2026-07-02"]),
        (
            "get_insights",
            ["activity", "categories", "--start", "2026-07-01", "--end", "2026-07-02"],
        ),
        ("get_backup_internet", ["network", "backup", "show"]),
        ("get_cellular_backup_usage", ["network", "backup", "status"]),
    ],
)
def test_premium_notice_goes_to_stderr(method: str, args: list[str]) -> None:
    mock_client = _mock_client_raising(method, EeroPremiumRequiredException("premium"))

    with patch("eeroctl.utils.EeroClient", return_value=mock_client):
        result = CliRunner().invoke(cli, ["--output", "json", *args])

    assert result.exit_code == ExitCode.PREMIUM_REQUIRED, result.output
    assert "requires Eero Plus" in result.stderr
    assert result.stdout == ""
