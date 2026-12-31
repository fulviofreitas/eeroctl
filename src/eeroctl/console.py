"""The console that every eeroctl command prints through.

Rich reads ``[text]`` in a string as a style tag. Names that come from the API or from the
command line can contain brackets, so a plain ``rich.console.Console`` drops ``[lab]`` from
``Printer [lab]``, raises ``MarkupError`` on ``Printer [/lab]``, and turns ``:smile:`` into an
emoji.

Two layers prevent that:

* :class:`EeroConsole` treats only eeroctl's own style tags as markup, and only when an opening
  tag has its closing tag. It prints every other bracket as is, and never raises ``MarkupError``.
* :func:`escape_data` escapes values before they go into a table or a panel, so a name that
  looks exactly like a pair of eeroctl tags (``[bold]x[/bold]``) is also printed as is.
"""

import re
from typing import Any, Optional, Union

from rich.console import Console, HighlighterType, JustifyMethod, OverflowMethod
from rich.markup import render
from rich.style import Style
from rich.text import Text

_COLORS = ("red", "green", "yellow", "blue", "magenta", "cyan")

#: The only style tags that eeroctl's own strings use.
MARKUP_STYLES = frozenset(("bold", "dim", *_COLORS, *(f"bold {color}" for color in _COLORS)))

# The same definition of a tag as Rich's own parser: optional backslashes, then [tag].
_TAG = re.compile(r"(\\*)(\[([a-z#/@][^[]*?)\])")


def _literal(match: "re.Match[str]") -> str:
    """Escape one tag so that Rich prints it, and the backslashes before it, as is."""
    backslashes, tag = match.group(1), match.group(2)
    return f"{backslashes * 2}\\{tag}"


def _paired_tags(text: str) -> "set[int]":
    """Return the start offsets of eeroctl's own tags that have a matching other half.

    A closing tag matches the outermost open tag of the same style, so in
    ``[red]Device '[red] lamp' not found[/red]`` the name keeps its brackets.
    """
    paired: "set[int]" = set()
    open_tags: "list[tuple[str, int]]" = []
    for match in _TAG.finditer(text):
        if len(match.group(1)) % 2:
            continue  # already escaped
        tag, start = match.group(3), match.start()
        if tag in MARKUP_STYLES:
            open_tags.append((tag, start))
        elif tag.startswith("/"):
            for index, (style, opened_at) in enumerate(open_tags):
                if style == tag[1:]:
                    paired.update((opened_at, start))
                    del open_tags[index]
                    break
    return paired


def _own_markup_only(text: str) -> str:
    """Escape every tag in *text* that is not one of eeroctl's own paired style tags."""
    if "[" not in text:
        return text
    paired = _paired_tags(text)

    def replace(match: "re.Match[str]") -> str:
        if match.start() in paired or len(match.group(1)) % 2:
            return match.group(0)
        return _literal(match)

    return _TAG.sub(replace, text)


def render_markup(text: str) -> Text:
    """Render eeroctl's own style tags in *text*; everything else stays literal.

    Use it where Rich would parse a string itself instead of asking the console: panel titles
    and status messages.
    """
    return render(_own_markup_only(text), emoji=False)


def escape_data(data: Any) -> Any:
    """Return *data* with every tag in its strings escaped, for use in a table or a panel.

    Dicts (keys included), lists and tuples are copied recursively. Other values are returned
    unchanged. Do not use the result for JSON, YAML, text or list output, which print literally.
    """
    if isinstance(data, str):
        return _TAG.sub(_literal, data)
    if isinstance(data, dict):
        return {escape_data(key): escape_data(value) for key, value in data.items()}
    if isinstance(data, list):
        return [escape_data(item) for item in data]
    if type(data) is tuple:
        return tuple(escape_data(item) for item in data)
    return data


class EeroConsole(Console):
    """A Rich console that interprets only eeroctl's own style tags."""

    def __init__(self, **kwargs: Any) -> None:
        """Create the console; emoji codes such as ``:smile:`` are printed as is."""
        kwargs.setdefault("emoji", False)
        super().__init__(**kwargs)

    def render_str(
        self,
        text: str,
        *,
        style: Union[str, Style] = "",
        justify: Optional[JustifyMethod] = None,
        overflow: Optional[OverflowMethod] = None,
        emoji: Optional[bool] = None,
        markup: Optional[bool] = None,
        highlight: Optional[bool] = None,
        highlighter: Optional[HighlighterType] = None,
    ) -> Text:
        """Render *text*, which Rich calls for every printed string and table cell."""
        if markup or (markup is None and self._markup):
            text = _own_markup_only(text)
        return super().render_str(
            text,
            style=style,
            justify=justify,
            overflow=overflow,
            emoji=emoji,
            markup=markup,
            highlight=highlight,
            highlighter=highlighter,
        )
