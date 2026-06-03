import pytest

from wechat_open_source_finder.core.models import SearchHit
from wechat_open_source_finder.core.search.base import SearchProviderError
from wechat_open_source_finder.core.search.duckduckgo_html import DuckDuckGoHtmlSearchClient
from wechat_open_source_finder.core.search.registry import (
    ENV_PROVIDER,
    available_providers,
    get_search_provider,
    register_provider,
)


def test_default_provider_is_duckduckgo() -> None:
    provider = get_search_provider()

    assert isinstance(provider, DuckDuckGoHtmlSearchClient)
    assert "duckduckgo" in available_providers()


def test_unknown_provider_raises_with_helpful_message() -> None:
    with pytest.raises(SearchProviderError) as excinfo:
        get_search_provider("does-not-exist")

    assert "does-not-exist" in str(excinfo.value)
    assert "Available" in str(excinfo.value)


def test_env_var_selects_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeProvider:
        def search(self, query: str) -> list[SearchHit]:
            return []

    register_provider("fake-env", FakeProvider)
    monkeypatch.setenv(ENV_PROVIDER, "fake-env")

    assert isinstance(get_search_provider(), FakeProvider)


def test_explicit_name_overrides_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_PROVIDER, "does-not-exist")

    provider = get_search_provider("duckduckgo")

    assert isinstance(provider, DuckDuckGoHtmlSearchClient)
