from __future__ import annotations

from typing import Protocol

import httpx


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0 Safari/537.36"
    )
}


class HttpTextTransport(Protocol):
    def get_text(self, url: str, *, headers: dict[str, str] | None = None) -> str: ...


class DefaultHttpTransport:
    def __init__(self, timeout: float = 20.0) -> None:
        self.client = httpx.Client(follow_redirects=True, timeout=timeout)

    def get_text(self, url: str, *, headers: dict[str, str] | None = None) -> str:
        merged = dict(DEFAULT_HEADERS)
        if headers:
            merged.update(headers)
        response = self.client.get(url, headers=merged)
        response.raise_for_status()
        return response.text

