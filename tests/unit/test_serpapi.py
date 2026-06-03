from pathlib import Path

import pytest

from wechat_open_source_finder.core.search.base import SearchProviderError
from wechat_open_source_finder.core.search.serpapi import (
    SerpApiSearchClient,
    parse_serpapi_results,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class RecordedTransport:
    def __init__(self, payload: str) -> None:
        self.payload = payload
        self.calls: list[str] = []

    def get_text(self, url: str, *, headers: dict[str, str] | None = None) -> str:
        self.calls.append(url)
        return self.payload


def test_parse_serpapi_results_skips_entries_without_link() -> None:
    payload = (FIXTURES / "serpapi_results.json").read_text(encoding="utf-8")

    hits = parse_serpapi_results("向量检索框架 混合检索", payload)

    assert [hit.url for hit in hits] == [
        "https://tech.example-source.com/posts/hybrid-retrieval",
        "https://tech.example-source.com/notes/recall",
    ]
    assert hits[0].title == "混合检索框架架构解析"
    assert hits[0].domain == "tech.example-source.com"
    assert hits[0].query == "向量检索框架 混合检索"


def test_search_uses_transport_and_passes_api_key() -> None:
    payload = (FIXTURES / "serpapi_results.json").read_text(encoding="utf-8")
    transport = RecordedTransport(payload)
    client = SerpApiSearchClient(api_key="test-key", transport=transport)

    hits = client.search("向量检索框架 混合检索")

    assert len(hits) == 2
    assert "api_key=test-key" in transport.calls[0]
    assert "engine=google" in transport.calls[0]


def test_search_without_api_key_raises() -> None:
    client = SerpApiSearchClient(api_key="", transport=RecordedTransport("{}"))

    with pytest.raises(SearchProviderError) as excinfo:
        client.search("anything")

    assert "WOSF_SERPAPI_KEY" in str(excinfo.value)


def test_serpapi_error_payload_raises() -> None:
    with pytest.raises(SearchProviderError) as excinfo:
        parse_serpapi_results("q", '{"error": "Invalid API key."}')

    assert "Invalid API key." in str(excinfo.value)
