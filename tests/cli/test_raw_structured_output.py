"""JSON and YAML output must reproduce the data exactly.

Rich's `Console.print` wraps long lines and interprets `[tags]` and `:emoji:`
codes. Applied to JSON or YAML that corrupts the data, or crashes.
"""

import ast
import json
from io import StringIO
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import yaml
from click.testing import CliRunner
from rich.console import Console

import eeroctl
from eeroctl.main import cli
from eeroctl.output import (
    OutputContext,
    OutputFormat,
    OutputManager,
    OutputRenderer,
    json_panel,
)

TRICKY_VALUES = [
    pytest.param("a long note " * 20, id="longer-than-terminal"),
    pytest.param("Printer [lab]", id="tag"),
    pytest.param("Printer [/lab]", id="closing-tag"),
    pytest.param("[bold]Printer[/bold]", id="style"),
    pytest.param("Printer :smile:", id="emoji-code"),
    pytest.param("Café 日本 😀", id="unicode"),
    pytest.param("a\tb\nc\\[d]", id="control-characters"),
]
LOADERS = {"json": json.loads, "yaml": yaml.safe_load}
SRC = Path(eeroctl.__file__).parent


@pytest.mark.parametrize("fmt", ["json", "yaml"])
@pytest.mark.parametrize("value", TRICKY_VALUES)
@pytest.mark.parametrize("terminal", [False, True], ids=["piped", "terminal"])
class TestExactOutput:
    def _console(self, terminal: bool) -> Console:
        return Console(file=StringIO(), width=80, force_terminal=terminal)

    def test_output_renderer(self, fmt: str, value: str, terminal: bool):
        console = self._console(terminal)
        ctx = OutputContext(format=OutputFormat(fmt))
        with patch.object(OutputContext, "console", console):
            OutputRenderer(ctx).render({"name": value, value: 1}, "eero.test/v1")
        assert LOADERS[fmt](console.file.getvalue())["data"] == {"name": value, value: 1}

    def test_output_manager(self, fmt: str, value: str, terminal: bool):
        console = self._console(terminal)
        OutputManager(console).render(fmt, {"name": value, value: 1}, "eero.test/v1", {})
        assert LOADERS[fmt](console.file.getvalue())["data"] == {"name": value, value: 1}


@pytest.mark.parametrize("value", ["Printer [lab]", "Printer [/lab]", "Printer :smile:"])
def test_json_panel_shows_markup_literally(value: str):
    console = Console(file=StringIO(), width=80)
    console.print(json_panel({"name": value}, "Title"))
    assert value in console.file.getvalue()


PANEL_COMMANDS = [
    pytest.param(["routing"], "advanced", "get_routing", id="routing"),
    pytest.param(["thread", "show"], "advanced", "get_thread", id="thread-show"),
    pytest.param(["support", "show"], "advanced", "get_support", id="support-show"),
    pytest.param(["backup", "status"], "backup", "get_cellular_backup_usage", id="backup-status"),
]


@pytest.mark.parametrize(("args", "module", "method"), PANEL_COMMANDS)
class TestPanelCommandsUseSharedRenderer:
    NAME = "Printer [/lab] :smile: " + "x " * 80

    def _invoke(self, fmt: str, args: list[str], module: str, method: str):
        client = MagicMock()
        client.get_cellular_backup_events = AsyncMock(return_value={"meta": {}, "data": []})
        setattr(client, method, AsyncMock(return_value={"meta": {}, "data": {"name": self.NAME}}))

        async def run_with_client(func):
            await func(client)

        with patch(f"eeroctl.commands.network.{module}.run_with_client", run_with_client):
            return CliRunner().invoke(
                cli, ["--no-color", "--network-id", "1", "--output", fmt, "network", *args]
            )

    @pytest.mark.parametrize("fmt", ["json", "yaml"])
    def test_structured_formats_print_the_envelope(self, args, module, method, fmt):
        result = self._invoke(fmt, args, module, method)
        assert result.exit_code == 0, result.output
        envelope = LOADERS[fmt](result.stdout)
        assert envelope["schema"].startswith("eero.network.")
        assert self.NAME in str(envelope["data"])

    def test_table_format_shows_the_panel(self, args, module, method):
        result = self._invoke("table", args, module, method)
        assert result.exit_code == 0, result.output
        assert "Printer [/lab] :smile:" in result.stdout


def test_only_output_module_serializes_for_display():
    """Commands must print JSON/YAML through `eeroctl.output`, never on their own.

    `json.dump` to a file (config, support bundle) is allowed.
    """
    banned = {"dumps", "safe_dump", "print_json"}
    offenders = []
    for path in SRC.rglob("*.py"):
        if path == SRC / "output.py":
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                continue
            owner = getattr(node.func.value, "id", "")
            if node.func.attr in banned or (owner == "yaml" and node.func.attr == "dump"):
                offenders.append(f"{path.relative_to(SRC)}:{node.lineno}")
    assert offenders == []
