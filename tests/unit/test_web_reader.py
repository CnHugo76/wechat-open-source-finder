from pathlib import Path

from wechat_open_source_finder.core.web_reader import WebReader

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class FakeTransport:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def get_text(self, url: str, *, headers: dict[str, str] | None = None) -> str:
        self.calls.append(url)
        if url == "https://example.com/post":
            raise RuntimeError("direct fetch blocked")
        if url == "https://r.jina.ai/http://example.com/post":
            return (
                "# Official MCP Registry\n\n"
                "Anthropic launches the Model Context Protocol registry."
            )
        raise AssertionError(f"unexpected url: {url}")


def test_reader_uses_jina_fallback_when_direct_fetch_fails() -> None:
    transport = FakeTransport()

    result = WebReader(transport=transport).read("http://example.com/post")

    assert result.fetch_source == "jina_fallback"
    assert "Model Context Protocol registry" in result.content
    assert transport.calls == [
        "http://example.com/post",
        "https://r.jina.ai/http://example.com/post",
    ]


def test_reader_extracts_title_and_text_from_direct_html() -> None:
    html = (FIXTURES / "article_page.html").read_text(encoding="utf-8")

    class DirectTransport:
        def get_text(self, url: str, *, headers: dict[str, str] | None = None) -> str:
            assert url == "https://example.com/post"
            return html

    result = WebReader(transport=DirectTransport()).read("https://example.com/post")

    assert result.fetch_source == "direct"
    assert result.title == "Official MCP Registry"
    assert "Claude Desktop and Cursor" in result.content

