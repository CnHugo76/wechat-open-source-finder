from __future__ import annotations

import re

from wechat_open_source_finder.core.phrase_extraction import (
    clean_text,
    extract_named_phrases,
    extract_parenthetical_phrases,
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

    for paragraph in _clean_paragraphs(content)[:4]:
        for exact_phrase in extract_parenthetical_phrases(paragraph):
            queries.append(exact_phrase)

        grouped = extract_named_phrases(paragraph)
        if len(grouped) >= 2:
            queries.append(" ".join(grouped[:4]))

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
