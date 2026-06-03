"""Serialize search outcomes to plain JSON-friendly dictionaries.

Used by the JSON API and the evaluation harness so callers can consume results
programmatically without depending on the dataclass types.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from wechat_open_source_finder.core.models import SearchOutcome


def outcome_to_dict(outcome: SearchOutcome) -> dict[str, Any]:
    """Convert a :class:`SearchOutcome` (with nested clusters/hits) to a dict."""
    return asdict(outcome)
