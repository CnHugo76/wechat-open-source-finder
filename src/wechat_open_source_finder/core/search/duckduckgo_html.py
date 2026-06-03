from __future__ import annotations

from urllib.parse import parse_qs, unquote, urlparse

from bs4 import BeautifulSoup

from wechat_open_source_finder.core.cache import FileCache, NullCache
from wechat_open_source_finder.core.http import DefaultHttpTransport, HttpTextTransport
from wechat_open_source_finder.core.models import SearchHit
from wechat_open_source_finder.core.search.base import SearchProviderError

__all__ = ["DuckDuckGoHtmlSearchClient", "SearchProviderError", "parse_search_results"]


class DuckDuckGoHtmlSearchClient:
    def __init__(
        self,
        *,
        transport: HttpTextTransport | None = None,
        cache: FileCache | None = None,
        endpoint: str = "https://html.duckduckgo.com/html/",
    ) -> None:
        self.transport = transport or DefaultHttpTransport()
        self.cache = cache or (FileCache() if transport is None else NullCache())
        self.endpoint = endpoint.rstrip("/")

    def search(self, query: str) -> list[SearchHit]:
        cache_key = f"duckduckgo:{query}"
        html = self.cache.get_text("search", cache_key)
        if html is None:
            encoded_query = query.replace(" ", "+")
            url = f"{self.endpoint}/?q={encoded_query}"
            html = self.transport.get_text(url, headers={"Accept": "text/html"})
            self.cache.set_text("search", cache_key, html)

        results = parse_search_results(html)
        return [
            SearchHit(query=query, title=result.title, url=result.url, snippet=result.snippet)
            for result in results
        ]


def parse_search_results(html: str) -> list[SearchHit]:
    lowered = html.lower()
    if "challenge-form" in lowered or "verify you are human" in lowered:
        raise SearchProviderError("DuckDuckGo returned a block page.")

    soup = BeautifulSoup(html, "html.parser")
    results: list[SearchHit] = []
    for node in soup.select("div.result"):
        anchor = node.select_one(".result__a")
        if anchor is None:
            continue
        raw_href = anchor.get("href", "")
        href = raw_href.strip() if isinstance(raw_href, str) else ""
        resolved_url = _resolve_result_url(href)
        if not resolved_url:
            continue
        snippet_node = node.select_one(".result__snippet")
        snippet = snippet_node.get_text(" ", strip=True) if snippet_node else ""
        results.append(
            SearchHit(
                query="",
                title=anchor.get_text(" ", strip=True),
                url=resolved_url,
                snippet=snippet,
            )
        )
    return results


def _resolve_result_url(href: str) -> str:
    if not href:
        return ""
    if href.startswith("//"):
        href = f"https:{href}"
    parsed = urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        encoded = parse_qs(parsed.query).get("uddg", [""])[0]
        return unquote(encoded)
    return href
