from __future__ import annotations

import re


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
    if title := _clean_text(title):
        queries.append(title)

    for paragraph in _clean_paragraphs(content)[:4]:
        for exact_phrase in _extract_parenthetical_phrases(paragraph):
            queries.append(exact_phrase)

        grouped = _extract_named_phrases(paragraph)
        if len(grouped) >= 2:
            queries.append(" ".join(grouped[:4]))

    deduped: list[str] = []
    seen: set[str] = set()
    for query in queries:
        normalized = _clean_text(query)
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
        lines = [_clean_text(line) for line in paragraph.splitlines()]
        kept_lines = [
            line for line in lines if line and not any(marker in line for marker in NOISE_MARKERS)
        ]
        if kept_lines:
            cleaned.append(" ".join(kept_lines))
    return cleaned


def _extract_parenthetical_phrases(paragraph: str) -> list[str]:
    pattern = re.compile(
        r"([A-Z][A-Za-z0-9+\-]*(?:\s+[A-Za-z][A-Za-z0-9+\-]*){1,6}\s*"
        r"\([A-Z0-9+\-]{2,12}\)(?:\s+[A-Za-z][A-Za-z0-9+\-]*){0,1})"
    )
    return [match.group(1).strip() for match in pattern.finditer(paragraph)]


def _extract_named_phrases(paragraph: str) -> list[str]:
    phrases = re.findall(r"[A-Za-z][A-Za-z0-9+#\-]*(?:\s+[A-Za-z][A-Za-z0-9+#\-]*){0,2}", paragraph)
    result: list[str] = []
    seen: set[str] = set()
    for phrase in phrases:
        cleaned = _clean_text(phrase)
        if not cleaned:
            continue
        if cleaned.lower() in {"today", "besides", "and", "for", "with"}:
            continue
        if not any(char.isupper() for char in cleaned):
            continue
        if cleaned in seen:
            continue
        seen.add(cleaned)
        result.append(cleaned)
    return result


def _clean_text(value: str) -> str:
    return " ".join((value or "").split())
