from wechat_open_source_finder.core.domain_ranker import rank_candidates
from wechat_open_source_finder.core.models import SearchHit


def test_rank_candidates_prefers_domain_hit_by_multiple_queries() -> None:
    hits = [
        SearchHit(
            query="Anthropic 发布 MCP 新规范实践",
            title="Official MCP Registry",
            url="https://blog.anthropic.com/mcp-registry",
            snippet="Anthropic introduces the Model Context Protocol registry.",
        ),
        SearchHit(
            query="Model Context Protocol (MCP) inspector",
            title="MCP Registry Launch",
            url="https://blog.anthropic.com/posts/mcp-launch",
            snippet="The registry works with Claude Desktop and Cursor.",
        ),
        SearchHit(
            query="Claude Desktop MCP Registry",
            title="Third-party commentary",
            url="https://random.example.com/posts/mcp",
            snippet="A summary of Anthropic's release.",
        ),
    ]

    outcome = rank_candidates(
        title="Anthropic 发布 MCP 新规范实践",
        content="Model Context Protocol (MCP) inspector Claude Desktop MCP Registry",
        hits=hits,
    )

    assert outcome.decision == "high_confidence"
    assert outcome.domain_clusters[0].domain == "blog.anthropic.com"
    assert outcome.domain_clusters[0].score > outcome.domain_clusters[1].score
    assert any("multiple queries" in reason for reason in outcome.domain_clusters[0].reasons)


def test_rank_candidates_returns_possible_when_domains_compete() -> None:
    hits = [
        SearchHit(
            query="MCP Registry",
            title="MCP Registry",
            url="https://blog.anthropic.com/mcp-registry",
            snippet="Registry launch.",
        ),
        SearchHit(
            query="MCP Registry",
            title="MCP Registry mirror",
            url="https://developer.example.com/article/mcp-registry",
            snippet="Registry launch mirror.",
        ),
    ]

    outcome = rank_candidates(
        title="MCP Registry",
        content="Registry launch for developers",
        hits=hits,
    )

    assert outcome.decision == "possible"
    assert len(outcome.domain_clusters) == 2


def test_rank_candidates_returns_not_found_without_candidates() -> None:
    outcome = rank_candidates(title="Missing", content="No hits", hits=[])

    assert outcome.decision == "not_found"
    assert outcome.top_candidates == []


def test_rank_candidates_matches_chinese_phrases_without_hardcoding() -> None:
    title = "向量检索框架的设计与实践"
    content = (
        "我们开源了「混合检索」框架，支持稠密向量与稀疏关键词的多路召回。\n"
        "该框架在多个业务线上线，显著提升了召回准确率。"
    )
    hits = [
        SearchHit(
            query=title,
            title="混合检索框架架构解析",
            url="https://tech.example-source.com/posts/hybrid-retrieval",
            snippet="深入介绍混合检索的多路召回与重排序设计。",
        ),
        SearchHit(
            query="召回准确率",
            title="混合检索实践笔记",
            url="https://tech.example-source.com/notes/recall",
            snippet="记录混合检索在生产环境的落地经验。",
        ),
        SearchHit(
            query=title,
            title="第三方转载摘要",
            url="https://aggregator.example.com/repost",
            snippet="一篇关于检索的文章摘要。",
        ),
    ]

    outcome = rank_candidates(title=title, content=content, hits=hits)

    top = outcome.domain_clusters[0]
    assert top.domain == "tech.example-source.com"
    assert top.score > outcome.domain_clusters[1].score
    assert any("source phrases" in reason for reason in top.reasons)

