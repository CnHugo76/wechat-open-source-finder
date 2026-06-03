"""Phrase extraction helpers shared by query building and ranking.

This module centralizes the logic that turns raw article text into the
distinctive phrases used both to build search queries and to score candidate
source pages. Keeping it in one place lets the query builder and the domain
ranker agree on what counts as a "high-signal" phrase.
"""

from __future__ import annotations

import re

# Stop words that look like named phrases but carry no source signal.
_NAMED_PHRASE_STOPWORDS = frozenset({"today", "besides", "and", "for", "with"})

_PARENTHETICAL_PATTERN = re.compile(
    r"([A-Z][A-Za-z0-9+\-]*(?:\s+[A-Za-z][A-Za-z0-9+\-]*){1,6}\s*"
    r"\([A-Z0-9+\-]{2,12}\)(?:\s+[A-Za-z][A-Za-z0-9+\-]*){0,1})"
)

_NAMED_PHRASE_PATTERN = re.compile(
    r"[A-Za-z][A-Za-z0-9+#\-]*(?:\s+[A-Za-z][A-Za-z0-9+#\-]*){0,2}"
)


def clean_text(value: str) -> str:
    """Collapse runs of whitespace into single spaces."""
    return " ".join((value or "").split())


def extract_parenthetical_phrases(paragraph: str) -> list[str]:
    """Extract Latin phrases that carry an acronym, e.g. ``Model Context Protocol (MCP)``."""
    return [match.group(1).strip() for match in _PARENTHETICAL_PATTERN.finditer(paragraph)]


def extract_named_phrases(paragraph: str) -> list[str]:
    """Extract distinctive capitalized Latin phrases (product and project names)."""
    result: list[str] = []
    seen: set[str] = set()
    for phrase in _NAMED_PHRASE_PATTERN.findall(paragraph):
        cleaned = clean_text(phrase)
        if not cleaned:
            continue
        if cleaned.lower() in _NAMED_PHRASE_STOPWORDS:
            continue
        if not any(char.isupper() for char in cleaned):
            continue
        if cleaned in seen:
            continue
        seen.add(cleaned)
        result.append(cleaned)
    return result
