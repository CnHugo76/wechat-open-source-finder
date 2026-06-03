"""Phrase extraction helpers shared by query building and ranking.

This module centralizes the logic that turns raw article text into the
distinctive phrases used both to build search queries and to score candidate
source pages. Keeping it in one place lets the query builder and the domain
ranker agree on what counts as a "high-signal" phrase.
"""

from __future__ import annotations

import re

# Stop words that look like named phrases but carry no source signal.
_NAMED_PHRASE_STOPWORDS = frozenset({"today", "besides", "and", "for", "with"})

_PARENTHETICAL_PATTERN = re.compile(
    r"([A-Z][A-Za-z0-9+\-]*(?:\s+[A-Za-z][A-Za-z0-9+\-]*){1,6}\s*"
    r"\([A-Z0-9+\-]{2,12}\)(?:\s+[A-Za-z][A-Za-z0-9+\-]*){0,1})"
)

_NAMED_PHRASE_PATTERN = re.compile(
    r"[A-Za-z][A-Za-z0-9+#\-]*(?:\s+[A-Za-z][A-Za-z0-9+#\-]*){0,2}"
)

# CJK Unified Ideographs (incl. Extension A). Used to detect Chinese text.
_CJK_PATTERN = re.compile(r"[㐀-鿿]")

# High-signal exact spans: text wrapped in Chinese (and full-width) quotes.
_QUOTE_PATTERNS = (
    re.compile(r"「([^」]{2,40})」"),
    re.compile(r"『([^』]{2,40})』"),
    re.compile(r"“([^”]{2,40})”"),
    re.compile(r"‘([^’]{2,40})’"),
    re.compile(r"《([^》]{2,40})》"),
    re.compile(r"【([^】]{2,40})】"),
)

# Sentence boundaries for Chinese (and mixed) text.
_SENTENCE_SPLIT_PATTERN = re.compile(r"[。！？；!?;\n]+")

# Separators preferred when truncating an over-long sentence.
_TRUNCATE_SEPARATORS = ("，", "、", "—", "：", " ")


def clean_text(value: str) -> str:
    """Collapse runs of whitespace into single spaces."""
    return " ".join((value or "").split())


def has_cjk(text: str) -> bool:
    """Return True when the text contains at least one CJK character."""
    return bool(_CJK_PATTERN.search(text or ""))


def count_cjk(text: str) -> int:
    """Count CJK characters in the text."""
    return len(_CJK_PATTERN.findall(text or ""))


def extract_quoted_phrases(text: str) -> list[str]:
    """Extract spans wrapped in Chinese/full-width quotes (titles, named things)."""
    result: list[str] = []
    seen: set[str] = set()
    for pattern in _QUOTE_PATTERNS:
        for match in pattern.finditer(text or ""):
            phrase = clean_text(match.group(1))
            if len(phrase) >= 2 and phrase not in seen:
                seen.add(phrase)
                result.append(phrase)
    return result


def extract_chinese_phrases(
    text: str,
    *,
    max_len: int = 38,
    min_cjk: int = 6,
    limit: int = 4,
) -> list[str]:
    """Pick distinctive Chinese sentences, truncated to a search-friendly length.

    Sentences with at least ``min_cjk`` CJK characters are kept, the most
    information-dense ones first. Over-long sentences are truncated at a natural
    separator so the resulting query stays specific without being unwieldy.
    """
    candidates: list[str] = []
    seen: set[str] = set()
    for raw_sentence in _SENTENCE_SPLIT_PATTERN.split(text or ""):
        sentence = clean_text(raw_sentence)
        if count_cjk(sentence) < min_cjk:
            continue
        phrase = _truncate(sentence, max_len)
        if phrase and phrase not in seen:
            seen.add(phrase)
            candidates.append(phrase)
    candidates.sort(key=lambda item: -count_cjk(item))
    return candidates[:limit]


def extract_keyword_query(text: str, *, limit: int = 6) -> str | None:
    """Build a keyword query from jieba word segmentation when jieba is installed.

    Returns ``None`` when jieba is unavailable or too few distinctive tokens are
    found, so callers can rely purely on the heuristic phrases otherwise.
    """
    tokens: list[str] = []
    seen: set[str] = set()
    for raw_token in _jieba_tokens(text):
        token = clean_text(raw_token)
        if len(token) < 2 or not has_cjk(token) or token in seen:
            continue
        seen.add(token)
        tokens.append(token)
        if len(tokens) >= limit:
            break
    if len(tokens) < 2:
        return None
    return " ".join(tokens)


def _truncate(sentence: str, max_len: int) -> str:
    if len(sentence) <= max_len:
        return sentence
    window = sentence[:max_len]
    for separator in _TRUNCATE_SEPARATORS:
        index = window.rfind(separator)
        if index >= max_len // 2:
            return window[:index].strip()
    return window.strip()


def _jieba_tokens(text: str) -> list[str]:
    try:
        import jieba
    except ImportError:
        return []
    return list(jieba.cut(text or ""))


def extract_parenthetical_phrases(paragraph: str) -> list[str]:
    """Extract Latin phrases that carry an acronym, e.g. ``Model Context Protocol (MCP)``."""
    return [match.group(1).strip() for match in _PARENTHETICAL_PATTERN.finditer(paragraph)]


def extract_named_phrases(paragraph: str) -> list[str]:
    """Extract distinctive capitalized Latin phrases (product and project names)."""
    result: list[str] = []
    seen: set[str] = set()
    for phrase in _NAMED_PHRASE_PATTERN.findall(paragraph):
        cleaned = clean_text(phrase)
        if not cleaned:
            continue
        if cleaned.lower() in _NAMED_PHRASE_STOPWORDS:
            continue
        if not any(char.isupper() for char in cleaned):
            continue
        if cleaned in seen:
            continue
        seen.add(cleaned)
        result.append(cleaned)
    return result
