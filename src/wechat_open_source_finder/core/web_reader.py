from __future__ import annotations

from dataclasses import asdict
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from wechat_open_source_finder.core.cache import FileCache, NullCache
from wechat_open_source_finder.core.http import DefaultHttpTransport, HttpTextTransport
from wechat_open_source_finder.core.models import ReadResult


class WebReader:
    def __init__(
        self,
        *,
        transport: HttpTextTransport | None = None,
        cache: FileCache | None = None,
    ) -> None:
        self.transport = transport or DefaultHttpTransport()
        self.cache = cache or (FileCache() if transport is None else NullCache())

    def read(self, url: str) -> ReadResult:
        normalized_url = _normalize_url(url)
        cached = self.cache.get_json("pages", normalized_url)
        if cached:
            return ReadResult(**cached)

        try:
            direct_payload = self.transport.get_text(normalized_url)
            result = _parse_direct_payload(direct_payload, normalized_url)
            if len(result.content) < 40:
                raise ValueError("direct extraction too thin")
        except Exception:
            fallback_payload = self.transport.get_text(f"https://r.jina.ai/{normalized_url}")
            result = _parse_fallback_payload(fallback_payload, normalized_url)

        self.cache.set_json("pages", normalized_url, asdict(result))
        return result


def _parse_direct_payload(payload: str, url: str) -> ReadResult:
    if not _looks_like_html(payload):
        return ReadResult(
            title="",
            content=_clean_text(payload),
            fetch_source="direct",
            final_url=url,
        )

    soup = BeautifulSoup(payload, "html.parser")
    title = _first_text(*_title_candidates(soup))
    content = _extract_html_text(soup)
    return ReadResult(title=title, content=content, fetch_source="direct", final_url=url)


def _title_candidates(soup: BeautifulSoup) -> list[str]:
    candidates: list[str] = []

    og_title = soup.select_one("meta[property='og:title']")
    if og_title is not None:
        content = og_title.get("content")
        if isinstance(content, str):
            candidates.append(content)

    if soup.title and soup.title.string:
        candidates.append(soup.title.string)

    h1 = soup.select_one("h1")
    if h1 is not None:
        candidates.append(h1.get_text(" ", strip=True))

    return candidates


def _parse_fallback_payload(payload: str, url: str) -> ReadResult:
    lines = [line.strip() for line in payload.splitlines() if line.strip()]
    title = ""
    body_lines = lines
    if lines and lines[0].startswith("#"):
        title = lines[0].lstrip("#").strip()
        body_lines = lines[1:]
    content = _clean_text(" ".join(body_lines))
    return ReadResult(title=title, content=content, fetch_source="jina_fallback", final_url=url)


def _extract_html_text(soup: BeautifulSoup) -> str:
    for selector in ("article", "main", "body"):
        node = soup.select_one(selector)
        if not node:
            continue
        text = node.get_text("\n", strip=True)
        cleaned = _clean_text(text)
        if cleaned:
            return cleaned
    return ""


def _normalize_url(url: str) -> str:
    stripped = (url or "").strip()
    if not stripped:
        return ""
    parsed = urlparse(stripped)
    if parsed.scheme:
        return stripped
    return f"https://{stripped}"


def _looks_like_html(payload: str) -> bool:
    lowered = payload.lower()
    return "<html" in lowered or "<body" in lowered or "<article" in lowered or "<p" in lowered


def _first_text(*values: str) -> str:
    for value in values:
        cleaned = _clean_text(value)
        if cleaned:
            return cleaned
    return ""


def _clean_text(value: str) -> str:
    return " ".join((value or "").split())
