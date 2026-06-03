from wechat_open_source_finder.core.phrase_extraction import (
    count_cjk,
    extract_chinese_phrases,
    extract_quoted_phrases,
    has_cjk,
)
from wechat_open_source_finder.core.query_builder import build_queries


def test_has_and_count_cjk() -> None:
    assert has_cjk("发布 MCP")
    assert not has_cjk("MCP Registry")
    assert count_cjk("今天发布") == 4
    assert count_cjk("hello") == 0


def test_extract_quoted_phrases_handles_chinese_quote_pairs() -> None:
    text = '官方称这是「模型上下文协议」的首个实现，详见《MCP 设计指南》一书。'

    phrases = extract_quoted_phrases(text)

    assert "模型上下文协议" in phrases
    assert "MCP 设计指南" in phrases


def test_extract_chinese_phrases_picks_distinctive_sentences() -> None:
    text = (
        "今天我们正式开放模型上下文协议的调试器，帮助开发者排查服务端能力。\n"
        "好。\n"
        "除此之外这次还一起发布了注册中心与编辑器集成示例，欢迎试用。"
    )

    phrases = extract_chinese_phrases(text)

    # The two long sentences are kept; the trivial "好" is dropped.
    assert any("模型上下文协议的调试器" in phrase for phrase in phrases)
    assert any("注册中心与编辑器集成示例" in phrase for phrase in phrases)
    assert all("好" != phrase for phrase in phrases)


def test_extract_chinese_phrases_truncates_long_sentences() -> None:
    long_sentence = (
        "我们在本次大会上详细介绍了全新的检索框架，"
        "并且演示了完整的端到端流程效果展示环节内容"
    )

    phrases = extract_chinese_phrases(long_sentence, max_len=20)

    assert phrases
    assert all(len(phrase) <= 20 for phrase in phrases)


def test_build_queries_for_pure_chinese_article() -> None:
    title = "深度解析检索框架的设计与落地"
    content = (
        "点击上方关注我们，获取更多内容。\n"
        "我们开源了一套面向中文场景的检索框架，支持多路召回与重排序。\n\n"
        "该框架在内部多个业务线上线，显著提升了召回的准确率与覆盖率。\n"
        "责编：小李"
    )

    queries = build_queries(title=title, content=content, max_queries=5)

    assert queries[0] == title
    # Chinese sentences become real search queries.
    assert any("检索框架" in query for query in queries)
    assert any("召回" in query for query in queries)
    # Noise lines are excluded.
    assert all("点击上方关注我们" not in query for query in queries)
    assert all("责编" not in query for query in queries)


def test_build_queries_handles_mixed_language_article() -> None:
    title = "Anthropic 发布 Model Context Protocol"
    content = (
        "我们正式发布 Model Context Protocol (MCP)，并提供 Claude Desktop 集成。\n"
        "这套协议让本地工具与模型之间的连接变得标准化。"
    )

    queries = build_queries(title=title, content=content, max_queries=6)

    assert queries[0] == title
    assert "Model Context Protocol (MCP)" in queries
    assert any("标准化" in query for query in queries)
