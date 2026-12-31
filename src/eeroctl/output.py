"""Output rendering layer for the Eero CLI.

Provides consistent output formatting across all commands:
- table: Rich formatted tables (default for read commands)
- list: One-item-per-line grep-friendly format
- json: Structured JSON with schema envelope
- yaml: YAML output format
- text: Plain text key-value format
"""

import json as json_lib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Protocol, Union

import yaml  # type: ignore[import-untyped]
from rich.console import Console
from rich.highlighter import ReprHighlighter
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .console import EeroConsole, render_markup


class OutputFormat(str, Enum):
    """Output format options."""

    TABLE = "table"
    LIST = "list"
    JSON = "json"
    YAML = "yaml"
    TEXT = "text"


class DetailLevel(str, Enum):
    """Detail level for output."""

    BRIEF = "brief"
    FULL = "full"


def _utc_timestamp() -> str:
    """Return the current time as an ISO-8601 UTC string with a ``Z`` suffix."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _print_json(console: Console, envelope: Dict[str, Any]) -> None:
    """Print *envelope* as JSON, byte for byte.

    Uses `Console.out`, not `Console.print`: `print` wraps long lines and
    interprets `[tags]` and `:emoji:` codes, which corrupts the data.
    """
    console.out(json_lib.dumps(envelope, indent=2, default=str), highlight=False)


def _print_yaml(console: Console, envelope: Dict[str, Any]) -> None:
    """Print *envelope* as YAML, byte for byte (see `_print_json`)."""
    console.out(
        yaml.dump(envelope, default_flow_style=False, sort_keys=False, allow_unicode=True),
        highlight=False,
    )


def _print_line(console: Console, text: str) -> None:
    """Print one line of `text`/`list` output as is, on one line (see `_print_json`)."""
    console.out(text, highlight=False)


def json_panel(data: Any, title: str) -> Panel:
    """Return a table-format panel showing *data* as JSON, without interpreting markup in it."""
    text = ReprHighlighter()(json_lib.dumps(data, indent=2, default=str))
    return Panel(text, title=title, border_style="blue")


@dataclass
class OutputMeta:
    """Metadata for JSON output envelope."""

    timestamp: str = field(default_factory=_utc_timestamp)
    network_id: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    # Extra command-specific meta fields (e.g. `next_cursor` for paginated reads
    # like `network events`/`network notifications history`), merged into the
    # envelope's top-level `meta` object alongside timestamp/network_id/warnings.
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OutputContext:
    """Context for output rendering."""

    format: OutputFormat = OutputFormat.TABLE
    detail: DetailLevel = DetailLevel.BRIEF
    quiet: bool = False
    no_color: bool = False
    network_id: Optional[str] = None

    # SDK unverified-write warning notes captured this invocation (migration
    # plan §3.3). Deliberately the *same* list object as
    # ``EeroCliContext.sdk_warnings`` when constructed via
    # ``EeroCliContext.renderer`` -- appends made after this ``OutputContext``
    # is built (e.g. during a write that happens after a read was rendered)
    # are still visible to ``render_json``/``render_yaml``'s default meta.
    warnings: List[str] = field(default_factory=list)

    # Console instance (created lazily)
    _console: Optional[Console] = field(default=None, repr=False)
    _err_console: Optional[Console] = field(default=None, repr=False)

    @property
    def console(self) -> Console:
        """Get the main console for stdout."""
        if self._console is None:
            self._console = EeroConsole(
                no_color=self.no_color,
                force_terminal=None if not self.no_color else False,
            )
        return self._console

    @property
    def err_console(self) -> Console:
        """Get the error console for stderr."""
        if self._err_console is None:
            self._err_console = EeroConsole(
                stderr=True,
                no_color=self.no_color,
                force_terminal=None if not self.no_color else False,
            )
        return self._err_console


class Renderable(Protocol):
    """Protocol for objects that can be rendered."""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON output."""
        ...

    def to_table_row(self) -> List[str]:
        """Convert to table row values."""
        ...

    def to_list_line(self) -> str:
        """Convert to single line for list output."""
        ...


class OutputRenderer:
    """Renders output in various formats."""

    def __init__(self, ctx: OutputContext):
        self.ctx = ctx

    def render(
        self,
        data: Union[Dict, List, Any],
        schema: str,
        table_columns: Optional[List[Dict[str, Any]]] = None,
        table_rows: Optional[List[List[str]]] = None,
        list_items: Optional[List[str]] = None,
        meta: Optional[OutputMeta] = None,
    ) -> None:
        """Render data in the current output format.

        This is the unified entry point that automatically routes to the
        appropriate format renderer based on the context's output format.

        Args:
            data: The data to render (used for json, yaml, text formats)
            schema: Schema identifier (e.g., "eero.network.list/v1")
            table_columns: Column definitions for table format (optional)
            table_rows: Row data for table format (optional)
            list_items: Items for list format (optional)
            meta: Optional metadata for structured outputs
        """
        if self.ctx.format == OutputFormat.JSON:
            self.render_json(data, schema, meta)
        elif self.ctx.format == OutputFormat.YAML:
            self.render_yaml(data, schema, meta)
        elif self.ctx.format == OutputFormat.TEXT:
            self.render_text(data, schema, meta)
        elif self.ctx.format == OutputFormat.LIST:
            if list_items is not None:
                self.render_list(list_items)
            elif isinstance(data, list):
                # Auto-generate list items from data
                items = []
                for item in data:
                    if isinstance(item, dict):
                        name = (
                            item.get("name")
                            or item.get("display_name")
                            or item.get("id", "Unknown")
                        )
                        items.append(str(name))
                    else:
                        items.append(str(item))
                self.render_list(items)
            else:
                self.render_list([str(data)])
        else:  # TABLE (default)
            if table_columns is not None and table_rows is not None:
                # Extract title from schema
                title = schema.split("/")[0].replace("eero.", "").replace(".", " ").title()
                self.render_table(title, table_columns, table_rows)
            else:
                # Fallback to text for single items
                self.render_text(data, schema, meta)

    def render_json(
        self,
        data: Union[Dict, List, Any],
        schema: str,
        meta: Optional[OutputMeta] = None,
    ) -> None:
        """Render data as JSON with envelope.

        Args:
            data: The data to render
            schema: Schema identifier (e.g., "eero.network.show/v1")
            meta: Optional metadata
        """
        if meta is None:
            meta = OutputMeta(network_id=self.ctx.network_id, warnings=list(self.ctx.warnings))

        envelope = {
            "schema": schema,
            "data": data,
            "meta": {
                "timestamp": meta.timestamp,
                "network_id": meta.network_id,
                "warnings": meta.warnings,
                **meta.extra,
            },
        }

        _print_json(self.ctx.console, envelope)

    def render_yaml(
        self,
        data: Union[Dict, List, Any],
        schema: str,
        meta: Optional[OutputMeta] = None,
    ) -> None:
        """Render data as YAML with envelope.

        Args:
            data: The data to render
            schema: Schema identifier (e.g., "eero.network.show/v1")
            meta: Optional metadata
        """
        if meta is None:
            meta = OutputMeta(network_id=self.ctx.network_id, warnings=list(self.ctx.warnings))

        envelope = {
            "schema": schema,
            "data": data,
            "meta": {
                "timestamp": meta.timestamp,
                "network_id": meta.network_id,
                "warnings": meta.warnings,
                **meta.extra,
            },
        }

        _print_yaml(self.ctx.console, envelope)

    def render_text(
        self,
        data: Union[Dict, List, Any],
        schema: str,
        meta: Optional[OutputMeta] = None,
    ) -> None:
        """Render data as plain text key-value pairs.

        Args:
            data: The data to render
            schema: Schema identifier (used for title)
            meta: Optional metadata (ignored in text output)
        """
        if data is None:
            return
        if isinstance(data, dict):
            self._render_text_dict(data)
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if i > 0:
                    _print_line(self.ctx.console, "---")
                if isinstance(item, dict):
                    self._render_text_dict(item)
                else:
                    _print_line(self.ctx.console, str(item))
        else:
            _print_line(self.ctx.console, str(data))

    def _render_text_dict(self, data: Dict[str, Any], prefix: str = "") -> None:
        """Render a dictionary as plain text key-value pairs."""
        for key, value in data.items():
            formatted_key = key.replace("_", " ").title()
            if isinstance(value, dict):
                _print_line(self.ctx.console, f"{prefix}{formatted_key}:")
                self._render_text_dict(value, prefix=prefix + "  ")
            elif isinstance(value, list):
                if not value:
                    _print_line(self.ctx.console, f"{prefix}{formatted_key}: (none)")
                elif all(isinstance(v, (str, int, float, bool)) for v in value):
                    _print_line(
                        self.ctx.console,
                        f"{prefix}{formatted_key}: {', '.join(str(v) for v in value)}",
                    )
                else:
                    _print_line(self.ctx.console, f"{prefix}{formatted_key}:")
                    for item in value:
                        if isinstance(item, dict):
                            self._render_text_dict(item, prefix=prefix + "  ")
                            _print_line(self.ctx.console, f"{prefix}  ---")
                        else:
                            _print_line(self.ctx.console, f"{prefix}  - {item}")
            elif value is None:
                _print_line(self.ctx.console, f"{prefix}{formatted_key}: -")
            elif isinstance(value, bool):
                _print_line(
                    self.ctx.console, f"{prefix}{formatted_key}: {'yes' if value else 'no'}"
                )
            else:
                _print_line(self.ctx.console, f"{prefix}{formatted_key}: {value}")

    def render_mutation_result(
        self,
        changed: bool,
        target: str,
        action: str,
        job_id: Optional[str] = None,
        message: Optional[str] = None,
        schema: Optional[str] = None,
    ) -> None:
        """Render result of a mutating operation.

        Args:
            changed: Whether the state was changed
            target: Target of the operation
            action: Action performed
            job_id: Optional job ID for async operations
            message: Optional human-readable message
            schema: Schema for JSON output
        """
        if self.ctx.format == OutputFormat.JSON:
            result = {
                "changed": changed,
                "target": target,
                "action": action,
            }
            if job_id:
                result["job_id"] = job_id

            self.render_json(result, schema or f"eero.mutation.{action}/v1")
        else:
            if not self.ctx.quiet:
                if message:
                    self.ctx.console.print(message)
                else:
                    status = "[green]✓[/green]" if changed else "[yellow]•[/yellow]"
                    self.ctx.console.print(f"{status} {action}: {target}")

    def render_table(
        self,
        title: str,
        columns: List[Dict[str, Any]],
        rows: List[List[str]],
    ) -> None:
        """Render data as a Rich table.

        Args:
            title: Table title
            columns: Column definitions with 'name' and optional 'style', 'justify'
            rows: Row data as list of lists
        """
        table = Table(title=title, show_header=True)

        for col in columns:
            table.add_column(
                col["name"],
                style=col.get("style"),
                justify=col.get("justify", "left"),
                no_wrap=col.get("no_wrap", False),
            )

        for row in rows:
            table.add_row(*row)

        self.ctx.console.print(table)

    def render_list(self, items: List[str]) -> None:
        """Render items as one-per-line list.

        Args:
            items: List of items to render
        """
        for item in items:
            _print_line(self.ctx.console, item)

    def render_panel(
        self,
        content: str,
        title: str,
        border_style: str = "blue",
    ) -> None:
        """Render content in a Rich panel.

        Args:
            content: Panel content
            title: Panel title
            border_style: Border color/style
        """
        panel = Panel(content, title=render_markup(title), border_style=border_style)
        self.ctx.console.print(panel)

    def render_error(self, message: str, hint: Optional[str] = None) -> None:
        """Render an error message to stderr.

        Args:
            message: Error message
            hint: Optional hint for resolution
        """
        self.ctx.err_console.print(f"[bold red]Error:[/bold red] {message}")
        if hint:
            self.ctx.err_console.print(f"[dim]Hint: {hint}[/dim]")

    def render_warning(self, message: str) -> None:
        """Render a warning message to stderr.

        Args:
            message: Warning message
        """
        self.ctx.err_console.print(f"[yellow]Warning:[/yellow] {message}")

    def render_sdk_warning_note(self, note: str) -> None:
        r"""Render one concise stderr line for an SDK uncharacterised-write warning.

        Migration plan §3.3: printed once per distinct write operation per
        command (deduplication happens in
        :meth:`~eeroctl.context.EeroCliContext.record_sdk_warning`, which
        returns ``None`` -- meaning "don't print" -- for a repeat). *note* is
        already fully formatted (``"note: unverified write (<op>); verify
        with \`<read command>\`"``); this method only owns where it goes
        (stderr, dim, never stdout, so ``--output json | jq`` stays clean).
        """
        self.ctx.err_console.print(f"[dim]{note}[/dim]", highlight=False)

    def render_success(self, message: str) -> None:
        """Render a success message.

        Args:
            message: Success message
        """
        if not self.ctx.quiet:
            self.ctx.console.print(f"[bold green]✓[/bold green] {message}")

    def render_info(self, message: str) -> None:
        """Render an info message.

        Args:
            message: Info message
        """
        if not self.ctx.quiet:
            self.ctx.console.print(f"[blue]ℹ[/blue] {message}")


# Convenience function to get renderer from click context
def get_renderer(ctx) -> OutputRenderer:
    """Get OutputRenderer from Click context.

    Args:
        ctx: Click context

    Returns:
        OutputRenderer instance
    """
    output_ctx = getattr(ctx.obj, "output_ctx", None)
    if output_ctx is None:
        output_ctx = OutputContext()
    return OutputRenderer(output_ctx)


class OutputManager:
    """Simplified output manager for easy format-based rendering."""

    # Define which columns to show for each resource type (based on schema prefix)
    COLUMN_CONFIGS = {
        "eero.network": ["id", "name", "status", "public_ip", "isp_name"],
        "eero.eero": ["eero_id", "location", "model", "status", "is_gateway", "ip_address"],
        "eero.client": ["id", "display_name", "ip", "mac", "connected", "connection_type"],
        "eero.profile": ["id", "name", "paused", "device_count"],
        "eero.activity": ["name", "category", "bytes", "time"],
        "eero.troubleshoot": [
            "network_name",
            "network_status",
            "internet",
            "mesh",
            "total_eeros",
            "total_clients",
        ],
    }

    def __init__(self, console: Console):
        self.console = console
        self._err_console = EeroConsole(stderr=True)

    def render(
        self,
        output_format: str,
        data: Union[Dict, List],
        schema: str,
        meta: Dict[str, Any],
    ) -> None:
        """Render data in the specified format.

        Args:
            output_format: Output format (table, list, json, yaml, text)
            data: Data to render
            schema: Schema identifier for JSON/YAML envelope
            meta: Metadata for JSON/YAML envelope
        """
        if output_format == "json":
            self._render_json(data, schema, meta)
        elif output_format == "yaml":
            self._render_yaml(data, schema, meta)
        elif output_format == "text":
            self._render_text(data, schema)
        elif output_format == "list":
            self._render_list(data, schema)
        else:
            self._render_table(data, schema)

    def _render_json(
        self,
        data: Union[Dict, List],
        schema: str,
        meta: Dict[str, Any],
    ) -> None:
        """Render as JSON with envelope."""
        envelope = {
            "schema": schema,
            "data": data,
            "meta": {
                "timestamp": meta.get("timestamp", _utc_timestamp()),
                "network_id": meta.get("network_id"),
                "warnings": meta.get("warnings", []),
            },
        }
        _print_json(self.console, envelope)

    def _render_yaml(
        self,
        data: Union[Dict, List],
        schema: str,
        meta: Dict[str, Any],
    ) -> None:
        """Render as YAML with envelope."""
        envelope = {
            "schema": schema,
            "data": data,
            "meta": {
                "timestamp": meta.get("timestamp", _utc_timestamp()),
                "network_id": meta.get("network_id"),
                "warnings": meta.get("warnings", []),
            },
        }
        _print_yaml(self.console, envelope)

    def _render_text(self, data: Union[Dict, List], schema: str = "") -> None:
        """Render as plain text key-value pairs."""
        if not data:
            return

        if isinstance(data, dict):
            self._render_text_dict(data)
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if i > 0:
                    _print_line(self.console, "---")
                if isinstance(item, dict):
                    self._render_text_dict(item)
                else:
                    _print_line(self.console, str(item))

    def _render_text_dict(self, data: Dict[str, Any], prefix: str = "") -> None:
        """Render a dictionary as plain text key-value pairs."""
        for key, value in data.items():
            formatted_key = key.replace("_", " ").title()
            if isinstance(value, dict):
                _print_line(self.console, f"{prefix}{formatted_key}:")
                self._render_text_dict(value, prefix=prefix + "  ")
            elif isinstance(value, list):
                if not value:
                    _print_line(self.console, f"{prefix}{formatted_key}: (none)")
                elif all(isinstance(v, (str, int, float, bool)) for v in value):
                    _print_line(
                        self.console,
                        f"{prefix}{formatted_key}: {', '.join(str(v) for v in value)}",
                    )
                else:
                    _print_line(self.console, f"{prefix}{formatted_key}:")
                    for item in value:
                        if isinstance(item, dict):
                            self._render_text_dict(item, prefix=prefix + "  ")
                            _print_line(self.console, f"{prefix}  ---")
                        else:
                            _print_line(self.console, f"{prefix}  - {item}")
            elif value is None:
                _print_line(self.console, f"{prefix}{formatted_key}: -")
            elif isinstance(value, bool):
                _print_line(self.console, f"{prefix}{formatted_key}: {'yes' if value else 'no'}")
            else:
                _print_line(self.console, f"{prefix}{formatted_key}: {value}")

    def _get_columns_for_schema(self, schema: str, data_keys: List[str]) -> List[str]:
        """Get the columns to display based on schema and available keys."""
        # Find matching column config
        for prefix, columns in self.COLUMN_CONFIGS.items():
            if schema.startswith(prefix):
                # Filter to only columns that exist in data
                return [c for c in columns if c in data_keys]

        # Fallback: pick first 6 simple columns (no nested objects)
        return data_keys[:6]

    def _format_value(self, value: Any) -> str:
        """Format a value for table/list display."""
        if value is None:
            return "[dim]-[/dim]"
        if isinstance(value, bool):
            return "[green]✓[/green]" if value else "[dim]✗[/dim]"
        if isinstance(value, (list, dict)):
            if not value:
                return "[dim]-[/dim]"
            if isinstance(value, list):
                return f"[dim]{len(value)} items[/dim]"
            return "[dim]...[/dim]"
        # Handle enum values (e.g. EeroNetworkStatus.ONLINE -> "online"). Only
        # real Enum instances are flattened this way -- plain strings that
        # happen to contain a single dot (an email, a "/2.2/networks/123" API
        # path, a "6.2" version string) must never be truncated. See
        # eeroctl-context security-review.md and the batch-1/2 review that
        # found `victim@example.com` -> `com` and `/2.2/networks/123` ->
        # `2/networks/123` from the previous substring-based heuristic.
        if isinstance(value, Enum):
            return str(value.name).lower()
        return str(value)

    def _value_text(self, value: Any) -> Text:
        """`_format_value` as `Text`, without interpreting markup in the value itself."""
        formatted = self._format_value(value)
        if value is None or isinstance(value, (bool, list, dict)):
            return Text.from_markup(formatted)
        return Text(formatted)

    def _render_table(self, data: Union[Dict, List], schema: str = "") -> None:
        """Render as Rich table with smart column selection."""
        if not data:
            self.console.print("[yellow]No data to display.[/yellow]")
            return

        # Handle single dict - render as key-value pairs
        if isinstance(data, dict):
            self._render_single_item(data, schema)
            return

        if not data:
            self.console.print("[yellow]No data to display.[/yellow]")
            return

        first_item = data[0]
        data_keys = list(first_item.keys())

        # Get columns to display
        columns = self._get_columns_for_schema(schema, data_keys)

        if not columns:
            self.console.print("[yellow]No displayable columns.[/yellow]")
            return

        # Create table
        table = Table(show_header=True, header_style="bold cyan", box=None)

        # Add columns
        for col in columns:
            col_name = col.replace("_", " ").title()
            table.add_column(col_name, no_wrap=True)

        # Add rows
        for item in data:
            row_values = [self._value_text(item.get(col)) for col in columns]
            table.add_row(*row_values)

        self.console.print(table)

    def _render_single_item(self, data: Dict, schema: str = "") -> None:
        """Render a single item as key-value pairs."""
        # Define important keys to show first
        priority_keys = ["id", "name", "display_name", "status", "ip", "public_ip", "isp_name"]

        # Get keys in order: priority first, then others
        all_keys = list(data.keys())
        ordered_keys = [k for k in priority_keys if k in all_keys]
        ordered_keys += [k for k in all_keys if k not in ordered_keys]

        # Only show non-null, non-complex values
        for key in ordered_keys:
            value = data.get(key)
            if value is None:
                continue
            if isinstance(value, (dict, list)) and not value:
                continue

            key_label = key.replace("_", " ").title()
            formatted = self._format_value(value)

            # Skip complex objects in single view
            if formatted in ["[dim]...[/dim]"]:
                continue

            line = Text.assemble((f"{key_label}:", "bold"), " ", self._value_text(value))
            self.console.print(self.console.highlighter(line))

    def _render_list(self, data: Union[Dict, List], schema: str = "") -> None:
        """Render as one-item-per-line list."""
        if not data:
            return

        # Handle single dict
        if isinstance(data, dict):
            name = data.get("name") or data.get("display_name") or data.get("id", "Unknown")
            status = data.get("status", "")
            suffix = f" ({self._value_text(status).plain})" if status else ""
            _print_line(self.console, f"{name}{suffix}")
            return

        # For list, show each item on its own line
        for item in data:
            if isinstance(item, dict):
                name = (
                    item.get("name")
                    or item.get("display_name")
                    or item.get("location")
                    or item.get("id", "Unknown")
                )
                status = item.get("status", "")
                ip = item.get("ip") or item.get("public_ip") or item.get("ip_address", "")

                parts = [str(name)]
                if status:
                    parts.append(f"({self._value_text(status).plain})")
                if ip:
                    parts.append(str(ip))

                _print_line(self.console, " ".join(parts))
            else:
                _print_line(self.console, str(item))


# Standard table definitions for common resources
NETWORK_TABLE_COLUMNS = [
    {"name": "ID", "style": "dim"},
    {"name": "Name", "style": "cyan"},
    {"name": "Status", "style": "green"},
    {"name": "Public IP", "style": "blue"},
    {"name": "ISP", "style": "magenta"},
]

EERO_TABLE_COLUMNS = [
    {"name": "ID", "style": "dim"},
    {"name": "Name", "style": "cyan"},
    {"name": "Model", "style": "green"},
    {"name": "IP", "style": "blue"},
    {"name": "Status"},
    {"name": "Role"},
    {"name": "Connection", "style": "magenta"},
]

CLIENT_TABLE_COLUMNS = [
    {"name": "ID", "style": "dim"},
    {"name": "Name", "style": "cyan"},
    {"name": "IP", "style": "green"},
    {"name": "MAC", "style": "yellow"},
    {"name": "Status"},
    {"name": "Type"},
    {"name": "Connection"},
]

PROFILE_TABLE_COLUMNS = [
    {"name": "ID", "style": "dim"},
    {"name": "Name", "style": "cyan"},
    {"name": "Devices", "justify": "right"},
    {"name": "Paused"},
    {"name": "Schedule"},
]
