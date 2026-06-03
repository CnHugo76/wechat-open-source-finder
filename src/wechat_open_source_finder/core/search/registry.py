"""Registry for selecting a search provider by name.

Lets the app and CLI pick a provider via argument or the ``WOSF_SEARCH_PROVIDER``
environment variable without importing concrete provider classes directly.
"""

from __future__ import annotations

import os
from collections.abc import Callable

from wechat_open_source_finder.core.search.base import SearchProvider, SearchProviderError
from wechat_open_source_finder.core.search.duckduckgo_html import DuckDuckGoHtmlSearchClient
from wechat_open_source_finder.core.search.serpapi import SerpApiSearchClient

DEFAULT_PROVIDER = "duckduckgo"
ENV_PROVIDER = "WOSF_SEARCH_PROVIDER"

ProviderFactory = Callable[..., SearchProvider]

_FACTORIES: dict[str, ProviderFactory] = {
    "duckduckgo": DuckDuckGoHtmlSearchClient,
    "serpapi": SerpApiSearchClient,
}


def register_provider(name: str, factory: ProviderFactory) -> None:
    """Register a provider factory under ``name`` (lower-cased)."""
    _FACTORIES[name.strip().lower()] = factory


def available_providers() -> list[str]:
    """Return the sorted names of registered providers."""
    return sorted(_FACTORIES)


def get_search_provider(name: str | None = None, **options: object) -> SearchProvider:
    """Build a search provider by name, falling back to the env var or default.

    Raises :class:`SearchProviderError` when the requested provider is unknown.
    """
    resolved = (name or os.getenv(ENV_PROVIDER) or DEFAULT_PROVIDER).strip().lower()
    try:
        factory = _FACTORIES[resolved]
    except KeyError:
        raise SearchProviderError(
            f"Unknown search provider {resolved!r}. "
            f"Available: {', '.join(available_providers())}."
        ) from None
    return factory(**options)
