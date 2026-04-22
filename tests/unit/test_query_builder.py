from wechat_open_source_finder.core.query_builder import build_queries


def test_build_queries_keeps_title_and_distinctive_phrases() -> None:
    title = "Anthropic 发布 MCP 新规范实践"
    content = """
    今天我们正式开放 Model Context Protocol (MCP) inspector，帮助开发者调试服务端能力。

    除了 Claude Desktop 之外，这次还一起发布了 MCP Registry 与 Cursor 集成示例。

    点击上方关注我们，获取更多内容。
    责编：小王
    """

    queries = build_queries(title=title, content=content, max_queries=5)

    assert queries[0] == title
    assert "Model Context Protocol (MCP) inspector" in queries
    assert any("Claude Desktop" in query and "MCP Registry" in query for query in queries)
    assert all("点击上方关注我们" not in query for query in queries)
    assert all("责编" not in query for query in queries)
    assert 2 <= len(queries) <= 5

