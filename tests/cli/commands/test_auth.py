"""Unit tests for eero.cli.commands.auth module.

Tests cover:
- auth login command
- auth logout command
- auth clear command
- auth status command
"""

import asyncio
import json
import logging
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from click.testing import CliRunner
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroNetworkException,
    EeroTimeoutException,
)
from keyring.errors import KeyringLocked, NoKeyringError

from eeroctl.const import KEYRING_ACCOUNT_NAME, KEYRING_SERVICE_NAME
from eeroctl.exit_codes import ExitCode
from eeroctl.main import cli


@pytest.fixture(autouse=True)
def _isolated_config_dir(tmp_path, monkeypatch):
    """Keep every test away from the real ``~/.config/eeroctl/config.json``.

    ``auth login`` and ``auth clear`` write and delete it through
    ``utils.get_config_file``, which these tests do not otherwise patch.
    """
    monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))


class _PlatformBackendError(Exception):
    """Stands in for a keyring backend's own error type.

    Real examples are ``secretstorage.exceptions.SecretServiceNotAvailableException``
    and ``pywintypes.error``: they derive from ``Exception`` directly, and come from
    packages that exist on only some platforms.
    """


class TestAuthGroup:
    """Tests for the auth command group."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_auth_help(self, runner):
        """Test auth group shows help."""
        result = runner.invoke(cli, ["auth", "--help"])

        assert result.exit_code == 0
        assert "Manage authentication" in result.output
        assert "login" in result.output
        assert "logout" in result.output
        assert "status" in result.output
        assert "clear" in result.output


class TestAuthLogin:
    """Tests for auth login command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_auth_login_help(self, runner):
        """Test auth login shows help."""
        result = runner.invoke(cli, ["auth", "login", "--help"])

        assert result.exit_code == 0
        assert "Login to your Eero account" in result.output
        assert "--force" in result.output
        assert "--no-keyring" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_already_authenticated_shows_message(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """Test shows message when already authenticated."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        # Create mock client
        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "login"])

        assert "Already authenticated" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_force_bypasses_existing_auth(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """Test --force bypasses existing authentication check."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        # Create mock client - authenticated but we're forcing new login
        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_client.clear_auth_data = AsyncMock()
        mock_build_client.return_value = mock_client

        # Use input to simulate user interaction
        runner.invoke(
            cli,
            ["auth", "login", "--force"],
            input="test@example.com\n123456\n",
        )
        # Should proceed to login flow, not show "Already authenticated"
        # (May fail on verification but should attempt)


class TestAuthLogout:
    """Tests for auth logout command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_auth_logout_help(self, runner):
        """Test auth logout shows help."""
        result = runner.invoke(cli, ["auth", "logout", "--help"])

        assert result.exit_code == 0
        assert "Logout from your Eero account" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_when_not_authenticated(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """Test logout when not authenticated shows message."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "logout"])

        assert result.exit_code == 0, result.output
        assert "Not logged in" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_success(self, mock_cookie_file, mock_build_client, runner, tmp_path):
        """Test successful logout."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.logout = AsyncMock(return_value=True)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "logout"])

        assert result.exit_code == 0, result.output
        assert "Logged out successfully" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_failure(self, mock_cookie_file, mock_build_client, runner, tmp_path):
        """Test logout failure."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.logout = AsyncMock(return_value=False)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        # A truthy __aexit__ result would swallow the SystemExit.
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "logout"])

        assert result.exit_code == ExitCode.GENERIC_ERROR, result.output
        assert "Failed to logout" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_validation_exception_maps_to_exit_2(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """A construction-time EeroValidationException (e.g. a bad
        EEROCTL_ACCEPT_LANGUAGE) exits 2, not an unhandled traceback."""
        from eero.exceptions import EeroValidationException

        mock_cookie_file.return_value = tmp_path / "cookies.json"
        mock_build_client.side_effect = EeroValidationException(
            "accept_language", "must be printable ASCII"
        )

        result = runner.invoke(cli, ["auth", "logout"])

        assert result.exit_code == 2

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_removes_pre_v8_backup(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """auth logout unlinks the plaintext pre-v8 credential backup, if present."""
        cookie_file = tmp_path / "cookies.json"
        mock_cookie_file.return_value = cookie_file
        backup_path = tmp_path / "cookies.json.pre-v8.bak"
        backup_path.write_text('{"session_id": "old-token"}')

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "logout"])

        assert not backup_path.exists()
        assert "removed pre-v8 credential backup" in result.stderr

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_logout_with_no_backup_prints_nothing_extra(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """No backup file present -> no message, no error."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "logout"])

        assert "removed pre-v8 credential backup" not in result.stderr


class TestAuthClear:
    """Tests for auth clear command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_auth_clear_help(self, runner):
        """Test auth clear shows help."""
        result = runner.invoke(cli, ["auth", "clear", "--help"])

        assert result.exit_code == 0
        assert "Clear all stored authentication" in result.output
        assert "--force" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_clear_prompts_for_confirmation(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """Test clear prompts for confirmation without --force."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        # Decline confirmation
        with patch("eeroctl.commands.auth.Confirm.ask", return_value=False):
            result = runner.invoke(cli, ["auth", "clear"])

        assert result.exit_code == ExitCode.SAFETY_RAIL, result.output
        assert "Cancelled" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_clear_with_force(self, mock_cookie_file, mock_build_client, runner, tmp_path):
        """Test clear with --force skips confirmation."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.clear_auth_data = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert "Authentication data cleared" in result.output

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_clear_removes_pre_v8_backup(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """auth clear unlinks the plaintext pre-v8 credential backup, if present."""
        cookie_file = tmp_path / "cookies.json"
        mock_cookie_file.return_value = cookie_file
        backup_path = tmp_path / "cookies.json.pre-v8.bak"
        backup_path.write_text('{"session_id": "old-token"}')

        mock_client = AsyncMock()
        mock_client.clear_auth_data = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert not backup_path.exists()
        assert "removed pre-v8 credential backup" in result.stderr

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_clear_with_no_backup_prints_nothing_extra(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """No backup file present -> no message, no error."""
        mock_cookie_file.return_value = tmp_path / "cookies.json"

        mock_client = AsyncMock()
        mock_client.clear_auth_data = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert "removed pre-v8 credential backup" not in result.stderr

    @patch("eeroctl.commands.auth.build_client")
    @patch("eeroctl.commands.auth.get_cookie_file")
    def test_clear_cancelled_confirmation_leaves_backup(
        self, mock_cookie_file, mock_build_client, runner, tmp_path
    ):
        """Declining the confirmation prompt must not remove the backup either."""
        cookie_file = tmp_path / "cookies.json"
        mock_cookie_file.return_value = cookie_file
        backup_path = tmp_path / "cookies.json.pre-v8.bak"
        backup_path.write_text('{"session_id": "old-token"}')

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        with patch("eeroctl.commands.auth.Confirm.ask", return_value=False):
            result = runner.invoke(cli, ["auth", "clear"])

        assert result.exit_code == ExitCode.SAFETY_RAIL, result.output
        assert "Cancelled" in result.output
        assert backup_path.exists()

    def test_clear_non_interactive_without_force_fails(self, runner):
        """Test clear in non-interactive mode without --force fails."""
        result = runner.invoke(cli, ["--non-interactive", "auth", "clear"])

        # Should fail because confirmation required
        assert (
            result.exit_code != 0
            or "requires confirmation" in result.output.lower()
            or "force" in result.output.lower()
        )

    @patch("eeroctl.commands.auth.build_client")
    def test_clear_validation_exception_maps_to_exit_2(self, mock_build_client, runner):
        """A construction-time EeroValidationException (e.g. a bad
        EEROCTL_ACCEPT_LANGUAGE) exits 2, not an unhandled traceback."""
        from eero.exceptions import EeroValidationException

        mock_build_client.side_effect = EeroValidationException(
            "accept_language", "must be printable ASCII"
        )

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert result.exit_code == 2


class TestAuthStatus:
    """Tests for auth status command."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @staticmethod
    def _session_info(tmp_path, *, present=True, schema_version=2, legacy_backup_present=False):
        return {
            "path": str(tmp_path / "cookies.json"),
            "present": present,
            "schema_version": schema_version,
            "legacy_backup_present": legacy_backup_present,
        }

    @staticmethod
    def _account_response():
        return {
            "meta": {"code": 200},
            "data": {
                "url": "/2.2/accounts/account_123",
                "id": "account_123",
                "name": "Test Account",
                "premium_status": "active",
                "premium_expiry": None,
                "created_at": None,
                "users": [
                    {
                        "id": "user_123",
                        "name": "Test User",
                        "email": "test@example.com",
                        "phone": None,
                        "role": "owner",
                        "created_at": None,
                    }
                ],
            },
        }

    def test_auth_status_help(self, runner):
        """Test auth status shows help."""
        result = runner.invoke(cli, ["auth", "status", "--help"])

        assert result.exit_code == 0
        assert "Show current authentication status" in result.output
        assert "--offline" in result.output
        assert "--check" in result.output
        normalized = " ".join(result.output.split())
        assert normalized.count("Mutually exclusive with") == 2

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_when_not_authenticated(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """Test status shows not authenticated."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(
            tmp_path, present=False, schema_version=None
        )

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status"])

        assert "Not authenticated" in result.output

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_not_authenticated_check_exits_auth_required(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """--check exits 3 when there is no stored token at all."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(
            tmp_path, present=False, schema_version=None
        )

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status", "--check"])

        assert result.exit_code == 3

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_when_authenticated(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """Test status shows authenticated with account info when the live probe succeeds."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status"])

        # Check for session and account info
        assert "Valid" in result.output or "valid" in result.output
        assert "Account" in result.output or "account_123" in result.output
        mock_client.get_account.assert_awaited_once()

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_invalid_session_shows_invalid(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """A stored token that the live probe rejects renders as Invalid, not a crash."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(side_effect=EeroAuthenticationException("expired"))
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status"])

        assert result.exit_code == 0
        assert "Invalid" in result.output

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_invalid_session_check_exits_auth_required(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """--check exits 3 when the stored token is present but the probe rejects it."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(side_effect=EeroAuthenticationException("expired"))
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status", "--check"])

        assert result.exit_code == 3

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_offline_skips_the_live_probe(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """--offline makes no get_account() call and reports 'Stored, not verified'."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status", "--offline"])

        mock_client.get_account.assert_not_awaited()
        assert "Stored, not verified" in result.output

    def test_status_offline_and_check_together_is_rejected(self, runner):
        """--offline --check exits 2: an unverified/revoked token must not read as OK.

        Previously this combination exited 0 unconditionally, since --check
        only ever looked at the (never-populated, because --offline skips
        the probe) invalid-session state -- a locally-stored but revoked
        token silently passed --check.
        """
        result = runner.invoke(cli, ["auth", "status", "--offline", "--check"])

        assert result.exit_code == 2
        normalized = " ".join(result.output.split())
        assert "--offline and --check cannot be used together" in normalized

    def test_status_offline_and_check_together_makes_no_api_call(self, runner):
        """The rejection happens before any client is even built."""
        with patch("eeroctl.commands.auth.build_client") as mock_build_client:
            runner.invoke(cli, ["auth", "status", "--offline", "--check"])

        mock_build_client.assert_not_called()

    @patch("eeroctl.commands.auth.get_auth_method")
    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_json_output(
        self, mock_build_client, mock_keyring, mock_session_info, mock_auth_method, runner, tmp_path
    ):
        """Test status with JSON output format uses the eero.auth.status/v2 schema."""
        mock_keyring.return_value = True
        mock_auth_method.return_value = "keyring"
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        data = json.loads(result.output)
        assert data["schema"] == "eero.auth.status/v2"
        assert data["data"]["authenticated"] is True
        assert data["data"]["session_valid"] is True
        assert data["data"]["auth_method"] == "keyring"
        assert data["data"]["storage"]["keyring"]["present"] is True
        assert data["data"]["storage"]["cookie_file"]["present"] is True
        assert data["data"]["storage"]["cookie_file"]["schema_version"] == 2
        assert data["data"]["account"]["id"] == "account_123"
        assert "session_expiry" not in json.dumps(data)

    @patch("eeroctl.commands.auth.get_auth_method")
    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_auth_method_is_cookie_file_verbatim(
        self, mock_build_client, mock_keyring, mock_session_info, mock_auth_method, runner, tmp_path
    ):
        """auth_method is the configured value ("cookie_file"), not "cookie"."""
        mock_keyring.return_value = False
        mock_auth_method.return_value = "cookie_file"
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        data = json.loads(result.output)
        assert data["data"]["auth_method"] == "cookie_file"

    @patch("eeroctl.commands.auth.get_auth_method")
    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_auth_method_independent_of_keyring_probe(
        self, mock_build_client, mock_keyring, mock_session_info, mock_auth_method, runner, tmp_path
    ):
        """auth_method reflects the *configured* method even when the keyring
        probe finds no record there: that fact lives in storage.keyring.present."""
        mock_keyring.return_value = False  # no record found in the keyring
        mock_auth_method.return_value = "keyring"  # but keyring IS the configured method
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        data = json.loads(result.output)
        assert data["data"]["auth_method"] == "keyring"
        assert data["data"]["storage"]["keyring"]["present"] is False

    @patch("eeroctl.commands.auth.get_auth_method")
    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_list_output_auth_method(
        self, mock_build_client, mock_keyring, mock_session_info, mock_auth_method, runner, tmp_path
    ):
        """--output list prints the same configured auth_method value."""
        mock_keyring.return_value = True
        mock_auth_method.return_value = "cookie_file"
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "list", "auth", "status"])

        assert "auth_method         cookie_file" in result.output

    @patch("eeroctl.commands.auth.get_auth_method")
    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_table_output_auth_method(
        self, mock_build_client, mock_keyring, mock_session_info, mock_auth_method, runner, tmp_path
    ):
        """The table's Auth Method row shows the configured method verbatim."""
        mock_keyring.return_value = True
        mock_auth_method.return_value = "cookie_file"
        mock_session_info.return_value = self._session_info(tmp_path)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status"])

        assert "cookie_file" in result.output

    @patch("eeroctl.commands.auth._get_session_info")
    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_list_output_has_schema_version_not_session_expiry(
        self, mock_build_client, mock_keyring, mock_session_info, runner, tmp_path
    ):
        """list format drops session_expiry and adds schema_version."""
        mock_keyring.return_value = False
        mock_session_info.return_value = self._session_info(tmp_path, schema_version=2)

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "list", "auth", "status"])

        assert "session_expiry" not in result.output
        assert "schema_version      2" in result.output

    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_reports_schema1_cookie_file(
        self, mock_build_client, mock_keyring, runner, schema1_cookie_file, monkeypatch
    ):
        """A legacy (schema 1) cookie file reports schema_version None."""
        monkeypatch.setattr("eeroctl.commands.auth.get_cookie_file", lambda: schema1_cookie_file)
        mock_keyring.return_value = False

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "list", "auth", "status"])

        assert "schema_version      N/A" in result.output

    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_reports_schema2_cookie_file(
        self, mock_build_client, mock_keyring, runner, schema2_cookie_file, monkeypatch
    ):
        """A current (schema 2) cookie file reports schema_version 2."""
        monkeypatch.setattr("eeroctl.commands.auth.get_cookie_file", lambda: schema2_cookie_file)
        mock_keyring.return_value = False

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "list", "auth", "status"])

        assert "schema_version      2" in result.output

    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_reports_legacy_backup_present(
        self, mock_build_client, mock_keyring, runner, schema2_cookie_file, monkeypatch
    ):
        """A .pre-v8.bak sibling reports legacy_backup_present: True."""
        monkeypatch.setattr("eeroctl.commands.auth.get_cookie_file", lambda: schema2_cookie_file)
        backup_path = schema2_cookie_file.with_name(schema2_cookie_file.name + ".pre-v8.bak")
        backup_path.write_text('{"session_id": "old-token"}')
        mock_keyring.return_value = False

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        table_result = runner.invoke(cli, ["auth", "status"])
        json_result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        assert "Legacy Backup" in table_result.output
        assert "Present" in table_result.output
        data = json.loads(json_result.output)
        assert data["data"]["storage"]["cookie_file"]["legacy_backup_present"] is True

    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_reports_no_legacy_backup(
        self, mock_build_client, mock_keyring, runner, schema2_cookie_file, monkeypatch
    ):
        """No .pre-v8.bak sibling reports legacy_backup_present: False."""
        monkeypatch.setattr("eeroctl.commands.auth.get_cookie_file", lambda: schema2_cookie_file)
        mock_keyring.return_value = False

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=self._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        data = json.loads(result.output)
        assert data["data"]["storage"]["cookie_file"]["legacy_backup_present"] is False


class TestCheckKeyringAvailable:
    """Tests for _check_keyring_available, the keyring probe helper."""

    def test_probes_using_the_sdk_constants(self, monkeypatch):
        """The probe must use eeroctl.const.KEYRING_*, not a hardcoded literal."""
        from eeroctl.commands import auth as auth_module

        calls = []

        class _FakeKeyring:
            @staticmethod
            def get_password(service, account):
                calls.append((service, account))
                return "a-token"

        monkeypatch.setitem(__import__("sys").modules, "keyring", _FakeKeyring())

        assert auth_module._check_keyring_available() is True
        assert calls == [(KEYRING_SERVICE_NAME, KEYRING_ACCOUNT_NAME)]

    def test_returns_false_when_no_token_stored(self, monkeypatch):
        from eeroctl.commands import auth as auth_module

        class _FakeKeyring:
            @staticmethod
            def get_password(service, account):
                return None

        monkeypatch.setitem(__import__("sys").modules, "keyring", _FakeKeyring())

        assert auth_module._check_keyring_available() is False

    @pytest.mark.parametrize(
        "exc",
        [
            NoKeyringError("no backend"),
            KeyringLocked("locked"),
            RuntimeError("Unable to initialize SecretService"),
            ValueError("keyrings.alt could not decode the stored value"),
            FileNotFoundError("no D-Bus socket"),
            _PlatformBackendError("not a KeyringError, not an OSError"),
        ],
        ids=lambda exc: type(exc).__name__,
    )
    def test_returns_false_for_any_backend_failure(self, monkeypatch, exc):
        """Backends raise platform-specific types that are not all KeyringError.

        The probe must answer False for every one of them, so ``auth status``
        never turns a broken keyring into a traceback.
        """
        from eeroctl.commands import auth as auth_module

        class _FakeKeyring:
            @staticmethod
            def get_password(service, account):
                raise exc

        monkeypatch.setitem(__import__("sys").modules, "keyring", _FakeKeyring())

        assert auth_module._check_keyring_available() is False

    def test_real_secretservice_backend_without_a_dbus_session(self, monkeypatch):
        """The premise of the broad catch, against the installed keyring package.

        With no D-Bus session the SecretService backend raises secretstorage's own
        error, which is neither a ``KeyringError`` nor an ``OSError``.
        """
        secretstorage = pytest.importorskip("secretstorage")
        import keyring
        from keyring.backends import SecretService
        from keyring.errors import KeyringError

        from eeroctl.commands import auth as auth_module

        monkeypatch.delenv("DBUS_SESSION_BUS_ADDRESS", raising=False)
        monkeypatch.setattr(keyring.core, "_keyring_backend", SecretService.Keyring())

        with pytest.raises(secretstorage.SecretServiceNotAvailableException) as raised:
            keyring.get_password(KEYRING_SERVICE_NAME, KEYRING_ACCOUNT_NAME)
        assert not isinstance(raised.value, (KeyringError, OSError))

        assert auth_module._check_keyring_available() is False


class TestSessionTokenOverride:
    """Tests for EEROCTL_SESSION_TOKEN (v8 migration plan §3.4, Q6)."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    def test_login_refuses_when_session_token_set(self, runner, monkeypatch):
        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "a-token")

        result = runner.invoke(cli, ["auth", "login"])

        assert result.exit_code == 2
        normalized = " ".join(result.output.split())
        assert "session comes from EEROCTL_SESSION_TOKEN" in normalized
        assert "unset it to manage stored credentials" in normalized

    def test_logout_refuses_when_session_token_set(self, runner, monkeypatch):
        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "a-token")

        result = runner.invoke(cli, ["auth", "logout"])

        assert result.exit_code == 2
        normalized = " ".join(result.output.split())
        assert "session comes from EEROCTL_SESSION_TOKEN" in normalized
        assert "unset it to manage stored credentials" in normalized

    def test_clear_refuses_when_session_token_set(self, runner, monkeypatch):
        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "a-token")

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert result.exit_code == 2
        normalized = " ".join(result.output.split())
        assert "session comes from EEROCTL_SESSION_TOKEN" in normalized
        assert "unset it to manage stored credentials" in normalized

    @patch("eeroctl.commands.auth._check_keyring_available")
    @patch("eeroctl.commands.auth.build_client")
    def test_status_reports_env_auth_method(
        self, mock_build_client, mock_keyring, runner, monkeypatch
    ):
        """auth status reports auth_method: env, no cookie file, no keyring probe."""
        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "a-token")

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=TestAuthStatus._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--output", "json", "auth", "status"])

        data = json.loads(result.output)
        assert data["schema"] == "eero.auth.status/v2"
        assert data["data"]["auth_method"] == "env"
        assert data["data"]["storage"]["cookie_file"]["present"] is False
        assert data["data"]["storage"]["keyring"]["present"] is False
        mock_client.set_session_token.assert_awaited_once_with("a-token")
        mock_keyring.assert_not_called()

    @patch("eeroctl.commands.auth.build_client")
    def test_status_debug_never_echoes_the_token(self, mock_build_client, runner, monkeypatch):
        """The token value never appears in stdout or stderr, even under --debug."""
        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "super-secret-value")

        mock_client = AsyncMock()
        mock_client.is_authenticated = True
        mock_client.get_account = AsyncMock(return_value=TestAuthStatus._account_response())
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock()
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["--debug", "auth", "status"])

        assert "super-secret-value" not in result.stdout
        assert "super-secret-value" not in result.stderr

    @patch("eeroctl.commands.auth.build_client")
    def test_status_invalid_token_maps_to_exit_2(self, mock_build_client, runner, monkeypatch):
        """A malformed EEROCTL_SESSION_TOKEN (EeroValidationException) exits 2."""
        from eero.exceptions import EeroValidationException

        monkeypatch.setenv("EEROCTL_SESSION_TOKEN", "bad\r\nvalue")

        mock_client = AsyncMock()
        mock_client.is_authenticated = False
        mock_client.set_session_token = AsyncMock(
            side_effect=EeroValidationException("token", "must be printable ASCII")
        )
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_build_client.return_value = mock_client

        result = runner.invoke(cli, ["auth", "status"])

        assert result.exit_code == 2


class TestAuthStatusHelpers:
    """Tests for the pure helpers behind ``eero auth status`` and the login flow."""

    @pytest.mark.parametrize(
        ("is_auth", "session_valid", "expected"),
        [
            (True, True, "valid"),
            (True, None, "stored_not_verified"),
            (True, False, "invalid"),
            (False, False, "not_authenticated"),
            (False, None, "stored_not_verified"),
        ],
    )
    def test_status_label(self, is_auth, session_valid, expected):
        from eeroctl.commands.auth import _STATUS_MARKUP, _status_label

        assert _status_label(is_auth, session_valid) == expected
        assert expected in _STATUS_MARKUP

    def test_parse_account_unwraps_envelope_and_derives_id_from_url(self):
        from eeroctl.commands.auth import _parse_account

        raw = {
            "data": {
                "url": "/2.2/accounts/12345/",
                "name": "Home",
                "premium_status": "active",
                "premium_expiry": 20301231,
                "created_at": None,
                "users": [{"email": "a@b.c", "role": "owner", "created_at": 1}, "junk"],
            }
        }

        parsed = _parse_account(raw)

        assert parsed is not None
        assert parsed["id"] == "12345"
        assert parsed["premium_expiry"] == "20301231"
        assert parsed["created_at"] is None
        assert [u["email"] for u in parsed["users"]] == ["a@b.c"]
        assert parsed["users"][0]["created_at"] == "1"
        assert parsed["users"][0]["name"] is None

    def test_parse_account_returns_none_for_non_dict_payload(self):
        from eeroctl.commands.auth import _parse_account

        assert _parse_account({"data": ["not", "a", "dict"]}) is None

    @pytest.mark.parametrize(
        ("response", "expected"),
        [
            ({"data": [{"id": 7}]}, "7"),
            ({"data": {"networks": [{"url": "/2.2/networks/99/"}]}}, "99"),
            ({"data": {"data": [{"id": "abc"}]}}, "abc"),
            ({"data": []}, None),
            ({"data": {"networks": [{"name": "no id"}]}}, None),
            ({}, None),
            # Nested container (eero-api 8.5.1 handles it upstream); indexing
            # the container directly used to raise KeyError: 0 here.
            ({"data": {"networks": {"count": 1, "data": [{"id": "n1"}]}}}, "n1"),
            ({"data": {"networks": {"count": 0, "data": []}}}, None),
            # Multi-Admin (eero-api 8.4.2): admin networks are appended after
            # the owned ones, so the owned network is still picked first.
            (
                {
                    "data": {
                        "networks": {
                            "count": 2,
                            "data": [
                                {"url": "/2.2/networks/owned1", "name": "Home"},
                                {"url": "/2.2/networks/admin9", "name": "Parents"},
                            ],
                        }
                    }
                },
                "owned1",
            ),
            # Malformed payloads: nothing to pick, never an exception.
            ({"data": "not-a-collection"}, None),
            ({"data": {"networks": {"count": 1, "data": ["not-an-object"]}}}, None),
            ({"data": ["not-an-object"]}, None),
            ({"data": [None]}, None),
            ({"data": [{"url": 12345}]}, "12345"),
        ],
    )
    def test_first_network_id(self, response, expected):
        from eeroctl.commands.auth import _first_network_id

        assert _first_network_id(response) == expected

    def test_session_reuse_counts_networks_not_envelope_keys(self):
        """`_try_reuse_session` used to print len(envelope) (always 2)."""
        import asyncio
        from unittest.mock import AsyncMock, MagicMock, patch

        from eeroctl.commands.auth import _try_reuse_session

        client = MagicMock()
        client.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"networks": {"count": 3, "data": [{"id": "a"}, {"id": "b"}, {"id": "c"}]}},
            }
        )
        console = MagicMock()
        cli_ctx = MagicMock()

        with patch("eeroctl.commands.auth.Confirm.ask", return_value=True):
            assert asyncio.run(_try_reuse_session(client, console, cli_ctx)) is True

        printed = " ".join(str(c.args[0]) for c in console.print.call_args_list if c.args)
        assert "Found 3 network(s)" in printed


class TestOfferResend:
    """``_offer_resend`` reports the public ``resend_verification_code`` outcome."""

    @staticmethod
    def _run(client: AsyncMock, answer: bool = True) -> str:
        import asyncio
        import io

        from rich.console import Console

        from eeroctl.commands.auth import _offer_resend

        buf = io.StringIO()
        console = Console(file=buf, force_terminal=False, width=120)
        cli_ctx = MagicMock()
        with patch("eeroctl.commands.auth.Confirm.ask", return_value=answer):
            asyncio.run(_offer_resend(client, console, cli_ctx))
        return buf.getvalue()

    def test_declined_makes_no_call(self):
        client = AsyncMock()
        out = self._run(client, answer=False)
        client.resend_verification_code.assert_not_called()
        assert out == ""

    def test_success_prints_resent(self):
        client = AsyncMock()
        client.resend_verification_code = AsyncMock(return_value=True)
        out = self._run(client)
        client.resend_verification_code.assert_awaited_once_with()
        assert "Code resent!" in out

    def test_api_level_failure_is_reported(self):
        client = AsyncMock()
        client.resend_verification_code = AsyncMock(return_value=False)
        out = self._run(client)
        assert "Could not resend code" in out
        assert "Code resent!" not in out

    def test_no_pending_login_does_not_crash(self):
        """8.4.0 raises when no login is pending; the login loop must survive it."""
        client = AsyncMock()
        client.resend_verification_code = AsyncMock(
            side_effect=EeroAuthenticationException("No login in progress")
        )
        out = self._run(client)
        assert "Could not resend code" in out
        assert "No login in progress" in out


class TestSavePreferredNetwork:
    """``_save_preferred_network`` is best-effort: only expected failures are swallowed."""

    @staticmethod
    def _client(**get_networks_kwargs) -> AsyncMock:
        client = AsyncMock()
        client.get_networks = AsyncMock(**get_networks_kwargs)
        return client

    @staticmethod
    def _run(client: AsyncMock) -> None:
        from eeroctl.commands.auth import _save_preferred_network

        asyncio.run(_save_preferred_network(client))

    def test_saves_the_first_network(self):
        client = self._client(return_value={"data": [{"id": 7}]})

        with patch("eeroctl.commands.auth.set_preferred_network") as save:
            self._run(client)

        save.assert_called_once_with("7")

    def test_no_network_to_remember_saves_nothing(self):
        client = self._client(return_value={"data": []})

        with patch("eeroctl.commands.auth.set_preferred_network") as save:
            self._run(client)

        save.assert_not_called()

    @pytest.mark.parametrize(
        "exc",
        [
            EeroNetworkException("connection refused"),
            EeroTimeoutException("Request timed out"),
            EeroAuthenticationException("expired"),
            EeroAPIException(500, "boom"),
        ],
        ids=lambda exc: type(exc).__name__,
    )
    def test_sdk_failure_is_swallowed_and_logged(self, exc, caplog):
        client = self._client(side_effect=exc)

        with (
            caplog.at_level(logging.DEBUG, logger="eeroctl.commands.auth"),
            patch("eeroctl.commands.auth.set_preferred_network") as save,
        ):
            self._run(client)

        save.assert_not_called()
        assert "Could not get networks for preferred" in caplog.text

    @pytest.mark.parametrize(
        "exc", [PermissionError("denied"), OSError("disk full")], ids=lambda e: type(e).__name__
    )
    def test_config_write_failure_is_swallowed(self, exc):
        client = self._client(return_value={"data": [{"id": 7}]})

        with patch("eeroctl.commands.auth.set_preferred_network", side_effect=exc) as save:
            self._run(client)

        save.assert_called_once_with("7")

    def test_malformed_networks_payload_is_ignored(self):
        client = self._client(return_value={"data": {"networks": ["not-an-object"]}})

        with patch("eeroctl.commands.auth.set_preferred_network") as save:
            self._run(client)

        save.assert_not_called()

    def test_unexpected_error_from_the_sdk_call_propagates(self):
        client = self._client(side_effect=RuntimeError("session used outside its context"))

        with patch("eeroctl.commands.auth.set_preferred_network"):
            with pytest.raises(RuntimeError, match="outside its context"):
                self._run(client)

    def test_unexpected_error_from_the_config_write_propagates(self):
        client = self._client(return_value={"data": [{"id": 7}]})

        with patch("eeroctl.commands.auth.set_preferred_network", side_effect=TypeError("bug")):
            with pytest.raises(TypeError, match="bug"):
                self._run(client)


class TestLoginWithPreferredNetworkFailure:
    """A failure to remember the preferred network never undoes a successful login."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @staticmethod
    def _login_client(**get_networks_kwargs) -> AsyncMock:
        client = AsyncMock()
        client.is_authenticated = False
        client.login = AsyncMock(return_value=True)
        client.verify = AsyncMock(return_value=True)
        client.get_networks = AsyncMock(**get_networks_kwargs)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        return client

    @pytest.fixture(autouse=True)
    def _no_session_token(self, monkeypatch):
        monkeypatch.delenv("EEROCTL_SESSION_TOKEN", raising=False)

    @patch("eeroctl.commands.auth.build_client")
    def test_sdk_failure_listing_networks_still_logs_in(self, mock_build_client, runner, tmp_path):
        mock_build_client.return_value = self._login_client(
            side_effect=EeroNetworkException("connection refused")
        )

        result = runner.invoke(cli, ["auth", "login"], input="test@example.com\n123456\n")

        assert result.exit_code == 0, result.output
        assert "Login successful!" in result.output
        config = json.loads((tmp_path / "config.json").read_text())
        assert config["preferred_network_id"] is None
        assert config["auth_method"] == "keyring"

    @patch("eeroctl.commands.auth.build_client")
    def test_login_saves_the_first_network_as_preferred(self, mock_build_client, runner, tmp_path):
        mock_build_client.return_value = self._login_client(
            return_value={"data": {"networks": [{"url": "/2.2/networks/3401709"}]}}
        )

        result = runner.invoke(cli, ["auth", "login"], input="test@example.com\n123456\n")

        assert result.exit_code == 0, result.output
        config = json.loads((tmp_path / "config.json").read_text())
        assert config["preferred_network_id"] == "3401709"

    @patch("eeroctl.commands.auth.build_client")
    def test_unexpected_error_listing_networks_is_not_hidden(self, mock_build_client, runner):
        mock_build_client.return_value = self._login_client(side_effect=RuntimeError("bug"))

        result = runner.invoke(cli, ["auth", "login"], input="test@example.com\n123456\n")

        assert result.exit_code != 0
        assert isinstance(result.exception, RuntimeError)


class TestAuthClearConfigFile:
    """``auth clear`` also deletes config.json; only an OS-level failure is tolerated."""

    @pytest.fixture
    def runner(self) -> CliRunner:
        """Create a CLI runner."""
        return CliRunner()

    @pytest.fixture(autouse=True)
    def _isolated_config(self, mock_client, tmp_path, monkeypatch):
        # Depends on mock_client so this runs after its EEROCTL_* scrub, which
        # unsets the module-wide EEROCTL_CONFIG_DIR and would expose the real config.
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))

    def test_deletes_config_file(self, runner, mock_client, tmp_path):
        config_file = tmp_path / "config.json"
        config_file.write_text("{}")

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert result.exit_code == 0, result.output
        assert not config_file.exists()
        assert "Authentication data cleared" in result.output

    def test_survives_a_config_file_that_cannot_be_deleted(self, runner, mock_client, tmp_path):
        """exists() is true but unlink() raises an OSError: the command still succeeds."""
        stubborn = tmp_path / "config.json"
        stubborn.mkdir()

        result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert result.exit_code == 0, result.output
        assert "Authentication data cleared" in result.output
        assert stubborn.is_dir()
        mock_client.clear_auth_data.assert_awaited_once()

    def test_unexpected_error_deleting_config_file_is_not_hidden(
        self, runner, mock_client, tmp_path
    ):
        config_file = MagicMock()
        config_file.exists.return_value = True
        config_file.unlink.side_effect = RuntimeError("bug")

        with patch("eeroctl.commands.auth.get_config_file", return_value=config_file):
            result = runner.invoke(cli, ["auth", "clear", "--force"])

        assert result.exit_code != 0
        assert isinstance(result.exception, RuntimeError)
        assert "Authentication data cleared" not in result.output


class TestAuthLoginVerificationCodes:
    """Only a successful login saves the auth method; running out of codes exits 3."""

    @pytest.fixture
    def client(self, mock_client, tmp_path, monkeypatch):
        # After mock_client, which scrubs EEROCTL_CONFIG_DIR.
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))
        mock_client.is_authenticated = False
        mock_client.login = AsyncMock(return_value=True)
        mock_client.get_networks = AsyncMock(return_value={"data": []})
        return mock_client

    @pytest.fixture
    def set_method(self):
        with patch("eeroctl.commands.auth.set_auth_method") as mocked:
            yield mocked

    @staticmethod
    def _login(runner, *codes):
        with (
            patch("eeroctl.commands.auth.Prompt.ask", side_effect=["me@example.com", *codes]),
            patch("eeroctl.commands.auth.Confirm.ask", return_value=False),
        ):
            return runner.invoke(cli, ["auth", "login", "--no-keyring"])

    @pytest.mark.parametrize(
        "verify",
        [{"return_value": False}, {"side_effect": EeroAuthenticationException("bad code")}],
        ids=["falsy-result", "sdk-error"],
    )
    def test_three_wrong_codes_exit_3_and_save_nothing(
        self, cli_runner, client, set_method, verify
    ):
        client.verify = AsyncMock(**verify)

        result = self._login(cli_runner, "1", "2", "3")

        assert result.exit_code == ExitCode.AUTH_REQUIRED, result.output
        assert "Too many failed attempts" in result.output
        assert client.verify.await_count == 3
        set_method.assert_not_called()

    @pytest.mark.parametrize("results", [[True], [False, False, True]], ids=["first", "third"])
    def test_accepted_code_saves_the_method_and_exits_0(
        self, cli_runner, client, set_method, results
    ):
        client.verify = AsyncMock(side_effect=results)

        result = self._login(cli_runner, *["123456"] * len(results))

        assert result.exit_code == 0, result.output
        set_method.assert_called_once_with("cookie_file")


class TestAuthClearConfirmation:
    """``auth clear`` honors every force spelling; otherwise it clears nothing unasked."""

    @pytest.fixture
    def config_file(self, mock_client, tmp_path, monkeypatch):
        # After mock_client, which scrubs EEROCTL_CONFIG_DIR.
        monkeypatch.setenv("EEROCTL_CONFIG_DIR", str(tmp_path))
        path = tmp_path / "config.json"
        path.write_text('{"preferred_network_id": "old123"}')
        return path

    def test_declined_prompt_exits_8_and_clears_nothing(self, cli_runner, mock_client, config_file):
        with patch("eeroctl.commands.auth.Confirm.ask", return_value=False) as ask:
            result = cli_runner.invoke(cli, ["auth", "clear"])

        assert result.exit_code == ExitCode.SAFETY_RAIL, result.output
        ask.assert_called_once()
        mock_client.clear_auth_data.assert_not_awaited()
        assert config_file.exists()

    @pytest.mark.parametrize("extra", [[], ["--non-interactive"]], ids=["tty", "non-interactive"])
    @pytest.mark.parametrize(
        ("root", "local", "env"),
        [
            (["--force"], [], {}),
            (["-y"], [], {}),
            (["--yes"], [], {}),
            ([], [], {"EEROCTL_FORCE": "1"}),
            ([], ["--force"], {}),
            ([], ["-f"], {}),
        ],
        ids=["global-force", "global-y", "global-yes", "env", "local-force", "local-f"],
    )
    def test_force_clears_without_prompting(
        self, cli_runner, mock_client, config_file, monkeypatch, extra, root, local, env
    ):
        for name, value in env.items():
            monkeypatch.setenv(name, value)

        with patch("eeroctl.commands.auth.Confirm.ask", return_value=False) as ask:
            result = cli_runner.invoke(cli, [*extra, *root, "auth", "clear", *local])

        assert result.exit_code == 0, result.output
        ask.assert_not_called()
        mock_client.clear_auth_data.assert_awaited_once()
        assert not config_file.exists()

    def test_non_interactive_without_force_exits_8(self, cli_runner, mock_client, config_file):
        with patch("eeroctl.commands.auth.Confirm.ask", return_value=False) as ask:
            result = cli_runner.invoke(cli, ["--non-interactive", "auth", "clear"])

        assert result.exit_code == ExitCode.SAFETY_RAIL, result.output
        ask.assert_not_called()
        mock_client.clear_auth_data.assert_not_awaited()
        assert config_file.exists()
