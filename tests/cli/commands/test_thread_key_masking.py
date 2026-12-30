"""`network thread show` must never print Thread keys or credentials."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from click.testing import CliRunner

from eeroctl.const import MASKED_VALUE
from eeroctl.formatting.generic import _SECRET_KEY_NAMES, mask_secrets, mask_thread_secrets
from eeroctl.main import cli

SECRET_FIELDS = [
    "network_key",
    "master_key",
    "pskc",
    "commissioning_credential",
    "active_operational_dataset",
    "active_dataset_tlvs",
    "psk",
    "pskd",
    "token",
    "commissioner_passphrase",
    "passcode",
]
RESPONSE = {
    "meta": {"code": 200},
    "data": {
        **{name: f"SENTINEL-{name}" for name in SECRET_FIELDS},
        "nested": {"network_key": "SENTINEL-nested"},
        "credentials": [{"network_name": "n", "value": "SENTINEL-c"}, "SENTINEL-c"],
        "active_dataset": {"hex": "SENTINEL-d"},
        "networkKey": "SENTINEL-camel",
        "pending_operational_dataset": None,
        "name": "HomeThread",
        "channel": 15,
        "enable_credential_syncing": True,
    },
}


@pytest.mark.parametrize("fmt", ["table", "list", "json", "yaml", "text"])
def test_thread_show_masks_keys(fmt: str):
    client = MagicMock()
    client.get_thread = AsyncMock(return_value=RESPONSE)

    async def run_with_client(func):
        await func(client)

    with patch("eeroctl.commands.network.advanced.run_with_client", run_with_client):
        result = CliRunner().invoke(
            cli, ["--no-color", "--network-id", "1", "--output", fmt, "network", "thread", "show"]
        )

    assert result.exit_code == 0, result.output
    assert "SENTINEL" not in result.output
    assert result.stdout.count(MASKED_VALUE) == len(SECRET_FIELDS) + 6
    assert "HomeThread" in result.stdout
    assert "15" in result.stdout


def test_thread_keys_are_masked_in_other_payloads():
    masked = mask_secrets({"thread": {"network_key": "s", "channel": 15}, "key": "not-a-secret"})
    assert masked == {"thread": {"network_key": MASKED_VALUE, "channel": 15}, "key": "not-a-secret"}


@pytest.mark.parametrize("name", _SECRET_KEY_NAMES)
def test_thread_masking_covers_every_general_secret_name(name: str):
    assert mask_thread_secrets({name: "s", f"x_{name}": "s"}) == {
        name: MASKED_VALUE,
        f"x_{name}": MASKED_VALUE,
    }


def test_flags_are_not_masked():
    data = {"enable_credential_syncing": True, "network_key_present": True}
    assert mask_secrets(data) == data
    assert mask_thread_secrets(data) == data
