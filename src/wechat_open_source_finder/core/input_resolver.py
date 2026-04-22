from __future__ import annotations

from urllib.parse import urlparse

from wechat_open_source_finder.core.models import ResolvedInput


def resolve_input(
    *,
    title: str,
    content: str,
    url: str,
    mp_name: str,
    reader,
) -> ResolvedInput:
    normalized_title = _clean(title)
    normalized_content = _clean(content)
    normalized_url = _clean(url)
    normalized_mp_name = _clean(mp_name)

    if normalized_content:
        return ResolvedInput(
            title=normalized_title,
            content=normalized_content,
            url=normalized_url,
            mp_name=normalized_mp_name,
            fetch_source="provided_content",
        )

    if not normalized_url:
        raise ValueError("content or url is required")

    read_result = reader.read(normalized_url)
    derived_title = normalized_title or read_result.title
    derived_content = _clean(read_result.content) or _url_hint(normalized_url, derived_title)

    return ResolvedInput(
        title=derived_title,
        content=derived_content,
        url=normalized_url,
        mp_name=normalized_mp_name,
        fetch_source=read_result.fetch_source,
    )


def _url_hint(url: str, title: str) -> str:
    parsed = urlparse(url)
    path_hint = parsed.path.replace("-", " ").replace("_", " ").strip("/")
    return _clean(f"{title} {path_hint}")


def _clean(value: str) -> str:
    return " ".join((value or "").split())

