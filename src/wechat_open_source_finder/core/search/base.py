"""Search provider abstractions.

A search provider turns a query string into candidate :class:`SearchHit`s.
Keeping the contract small (a single ``search`` method) makes providers easy to
swap — the default scrapes DuckDuckGo HTML, but users can plug in an official
search API instead.
"""

from __future__ import annotations

from typing import Protocol

from wechat_open_source_finder.core.models import SearchHit


class SearchProviderError(RuntimeError):
    """Search provider returned a block page or otherwise unusable response."""


class SearchProvider(Protocol):
    def search(self, query: str) -> list[SearchHit]: ...
