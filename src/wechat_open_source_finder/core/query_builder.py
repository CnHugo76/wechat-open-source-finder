from __future__ import annotations

import re

from wechat_open_source_finder.core.phrase_extraction import (
    clean_text,
    extract_chinese_phrases,
    extract_keyword_query,
    extract_named_phrases,
    extract_parenthetical_phrases,
    extract_quoted_phrases,
)

NOISE_MARKERS = (
    "点击上方",
    "关注我们",
    "扫码",
    "责编",
    "来源：",
    "来源:",
    "转载请",
    "免责声明",
)


def build_queries(title: str, content: str, max_queries: int = 5) -> list[str]:
    queries: list[str] = []
    if title := clean_text(title):
        queries.append(title)

    paragraphs = _clean_paragraphs(content)
    cleaned_text = "\n".join(paragraphs)

    # High-signal exact spans (quoted titles/names) come first.
    queries.extend(extract_quoted_phrases(cleaned_text))

    # Latin product/project phrases, per paragraph.
    for paragraph in paragraphs[:4]:
        queries.extend(extract_parenthetical_phrases(paragraph))

        grouped = extract_named_phrases(paragraph)
        if len(grouped) >= 2:
            queries.append(" ".join(grouped[:4]))

    # Distinctive Chinese sentences — the core signal for WeChat articles.
    queries.extend(extract_chinese_phrases(cleaned_text))

    # Optional jieba keyword query (no-op unless jieba is installed).
    if keyword_query := extract_keyword_query(cleaned_text):
        queries.append(keyword_query)

    deduped: list[str] = []
    seen: set[str] = set()
    for query in queries:
        normalized = clean_text(query)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        deduped.append(normalized)
        if len(deduped) >= max_queries:
            break
    return deduped


def _clean_paragraphs(content: str) -> list[str]:
    raw_paragraphs = re.split(r"\n\s*\n+", content or "")
    cleaned: list[str] = []
    for paragraph in raw_paragraphs:
        lines = [clean_text(line) for line in paragraph.splitlines()]
        kept_lines = [
            line for line in lines if line and not any(marker in line for marker in NOISE_MARKERS)
        ]
        if kept_lines:
            cleaned.append(" ".join(kept_lines))
    return cleaned
