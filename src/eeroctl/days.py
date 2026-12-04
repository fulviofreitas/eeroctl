"""Day-name parsing shared by schedule commands.

The eero API takes capitalised full day names (``"Monday"``) for both profile
schedules (eero-api 8.4.4: lowercase refused with 400) and power-saving
schedules (live-verified 2026-12-03: ``"mon"`` and ``"monday"`` refused with
``error.form.errors``). The CLI accepts full names or three-letter
abbreviations in any case and sends the canonical names.
"""

from typing import Any, Dict, List, Optional, Tuple

import click
from eero.api.schedule import ALL_DAYS

#: Lower-case full name or three-letter abbreviation -> canonical name.
DAY_ALIASES: Dict[str, str] = {}
for _day in ALL_DAYS:
    DAY_ALIASES[_day.lower()] = _day
    DAY_ALIASES[_day[:3].lower()] = _day


def canonical_day(token: str, param_hint: str) -> str:
    """Return the canonical name for one day token.

    Raises:
        click.BadParameter: If *token* is not a day name or abbreviation.
    """
    canonical = DAY_ALIASES.get(token.strip().lower())
    if canonical is None:
        raise click.BadParameter(
            f"unknown day {token!r}; use names like Monday or mon (any case)",
            param_hint=param_hint,
        )
    return canonical


def canonical_days(tokens: Any, param_hint: str) -> List[str]:
    """Canonicalise day tokens, keeping the given order and dropping duplicates."""
    days: List[str] = []
    for token in tokens:
        if not token.strip():
            continue
        canonical = canonical_day(token, param_hint)
        if canonical not in days:
            days.append(canonical)
    return days


def repeated_day_callback(
    ctx: click.Context, param: click.Parameter, value: Tuple[str, ...]
) -> Optional[Tuple[str, ...]]:
    """Click callback for a repeatable ``--day`` option."""
    if not value:
        return value
    return tuple(canonical_days(value, "--day"))
