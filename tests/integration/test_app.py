from fastapi.testclient import TestClient

from wechat_open_source_finder.app.main import create_app
from wechat_open_source_finder.app.service import SearchService
from wechat_open_source_finder.core.models import SearchHit


class FakeReader:
    def read(self, url: str):
        raise AssertionError("reader should not be called when content is provided")


class FakeSearchClient:
    def search(self, query: str):
        if "MCP" in query:
            return [
                SearchHit(
                    query=query,
                    title="Official MCP Registry",
                    url="https://blog.anthropic.com/mcp-registry",
                    snippet="Anthropic introduces the Model Context Protocol registry.",
                )
            ]
        return []


def test_get_index_page_renders_form() -> None:
    client = TestClient(create_app())

    response = client.get("/")

    assert response.status_code == 200
    assert "查找公开源" in response.text


def test_post_search_renders_result_page() -> None:
    service = SearchService(reader=FakeReader(), search_client=FakeSearchClient())
    client = TestClient(create_app(service=service))

    response = client.post(
        "/search",
        data={
            "title": "Anthropic 发布 MCP 新规范实践",
            "content": "Model Context Protocol (MCP) inspector Claude Desktop MCP Registry",
            "url": "",
            "mp_name": "",
        },
    )

    assert response.status_code == 200
    assert "high_confidence" in response.text
    assert "blog.anthropic.com" in response.text
    assert "Official MCP Registry" in response.text


def test_post_search_requires_content_or_url() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/search",
        data={"title": "", "content": "", "url": "", "mp_name": ""},
    )

    assert response.status_code == 422
