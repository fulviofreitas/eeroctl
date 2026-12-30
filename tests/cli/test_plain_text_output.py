"""`text`, `list` and generic `table` output must show values as they are."""

from io import StringIO
from unittest.mock import patch

import pytest
from rich.console import Console

from eeroctl.output import OutputContext, OutputFormat, OutputManager, OutputRenderer

TRICKY_VALUES = [
    pytest.param("Printer [lab]", id="tag"),
    pytest.param("Printer [/lab]", id="closing-tag"),
    pytest.param("[bold]Printer[/bold]", id="style"),
    pytest.param("Printer :smile:", id="emoji-code"),
    pytest.param("C:\\[dir]\\", id="backslash"),
]
LONG = "a long note " * 20 + "end"


def _render(cls: str, fmt: str, data) -> str:
    console = Console(file=StringIO(), width=80)
    if cls == "manager":
        OutputManager(console).render(fmt, data, "eero.test/v1", {})
    else:
        with patch.object(OutputContext, "console", console):
            OutputRenderer(OutputContext(format=OutputFormat(fmt))).render(data, "eero.test/v1")
    return console.file.getvalue()


@pytest.mark.parametrize("cls", ["renderer", "manager"])
@pytest.mark.parametrize("value", TRICKY_VALUES)
def test_text_shows_values_literally(cls: str, value: str):
    data = {"name": value, "nested": {"n": value}, "plain": [value], "mixed": [value, {"m": value}]}
    assert _render(cls, "text", data) == (
        f"Name: {value}\nNested:\n  N: {value}\nPlain: {value}\n"
        f"Mixed:\n  - {value}\n  M: {value}\n  ---\n"
    )
    assert _render(cls, "text", [value, value]) == f"{value}\n---\n{value}\n"


@pytest.mark.parametrize("cls", ["renderer", "manager"])
@pytest.mark.parametrize("value", [*TRICKY_VALUES, pytest.param(LONG, id="long")])
def test_list_prints_one_literal_line_per_item(cls: str, value: str):
    assert _render(cls, "list", [{"name": value}, value]) == f"{value}\n{value}\n"


@pytest.mark.parametrize("cls", ["renderer", "manager"])
def test_text_keeps_long_values_on_one_line(cls: str):
    assert _render(cls, "text", {"note": LONG}) == f"Note: {LONG}\n"


@pytest.mark.parametrize("value", TRICKY_VALUES)
def test_list_status_and_ip(value: str):
    item = {"name": value, "status": value, "ip": "192.0.2.1"}
    assert _render("manager", "list", [item]) == f"{value} ({value}) 192.0.2.1\n"
    assert _render("manager", "list", item) == f"{value} ({value})\n"
    assert _render("manager", "list", {"name": "n", "status": True}) == "n (✓)\n"


@pytest.mark.parametrize("value", TRICKY_VALUES)
def test_generic_table_shows_values_literally(value: str):
    rows = _render("manager", "table", [{"name": value}]).splitlines()
    assert rows[1].strip() == value
    assert _render("manager", "table", {"name": value}) == f"Name: {value}\n"
