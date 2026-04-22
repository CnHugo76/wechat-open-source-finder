from pathlib import Path

import pytest

from wechat_open_source_finder.core.search.duckduckgo_html import (
    SearchProviderError,
    parse_search_results,
)


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_parse_search_results_extracts_title_url_and_snippet() -> None:
    html = (FIXTURES / "duckduckgo_results.html").read_text(encoding="utf-8")

    results = parse_search_results(html)

    assert len(results) == 2
    assert results[0].title == "Official MCP Registry"
    assert results[0].url == "https://blog.anthropic.com/mcp-registry"
    assert "Model Context Protocol registry" in results[0].snippet
    assert results[1].domain == "docs.example.dev"


def test_parse_search_results_raises_for_block_page() -> None:
    html = "<html><body><form id='challenge-form'>Please verify you are human</form></body></html>"

    with pytest.raises(SearchProviderError):
        parse_search_results(html)

