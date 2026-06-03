"""Search provider backed by the SerpAPI Google Search API.

This is an optional, API-key based alternative to the default DuckDuckGo HTML
scraper. Set ``WOSF_SERPAPI_KEY`` and select it with
``WOSF_SEARCH_PROVIDER=serpapi``. The HTTP transport is injectable so the
parser can be tested offline against recorded responses.
"""

from __future__ import annotations

import json
import os
from urllib.parse import urlencode

from wechat_open_source_finder.core.http import DefaultHttpTransport, HttpTextTransport
from wechat_open_source_finder.core.models import SearchHit
from wechat_open_source_finder.core.search.base import SearchProviderError

ENV_API_KEY = "WOSF_SERPAPI_KEY"


class SerpApiSearchClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        transport: HttpTextTransport | None = None,
        endpoint: str = "https://serpapi.com/search",
        engine: str = "google",
    ) -> None:
        self.api_key = api_key or os.getenv(ENV_API_KEY, "")
        self.transport = transport or DefaultHttpTransport()
        self.endpoint = endpoint
        self.engine = engine

    def search(self, query: str) -> list[SearchHit]:
        if not self.api_key:
            raise SearchProviderError(
                f"SerpAPI key missing; set the {ENV_API_KEY} environment variable."
            )
        params = urlencode({"engine": self.engine, "q": query, "api_key": self.api_key})
        url = f"{self.endpoint}?{params}"
        payload = self.transport.get_text(url, headers={"Accept": "application/json"})
        return parse_serpapi_results(query, payload)


def parse_serpapi_results(query: str, payload: str) -> list[SearchHit]:
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise SearchProviderError("SerpAPI returned invalid JSON.") from exc

    if isinstance(data, dict) and data.get("error"):
        raise SearchProviderError(f"SerpAPI error: {data['error']}")

    results: list[SearchHit] = []
    organic = data.get("organic_results", []) if isinstance(data, dict) else []
    for item in organic:
        link = str(item.get("link") or "").strip()
        if not link:
            continue
        results.append(
            SearchHit(
                query=query,
                title=str(item.get("title") or ""),
                url=link,
                snippet=str(item.get("snippet") or ""),
            )
        )
    return results
