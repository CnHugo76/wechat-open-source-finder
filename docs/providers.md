# Search providers

The finder issues web searches through a pluggable **search provider**. The
default scrapes DuckDuckGo HTML (no API key); an optional SerpAPI provider uses
an official API. Providers are selected by name or environment variable.

## Selecting a provider

| Method | Example |
| --- | --- |
| Environment variable | `WOSF_SEARCH_PROVIDER=serpapi` |
| In code | `SearchService(provider="serpapi")` |
| Inject an instance | `SearchService(search_client=MyProvider())` |

When no provider is specified, the registry falls back to
`WOSF_SEARCH_PROVIDER`, then to the `duckduckgo` default.

## Built-in providers

### `duckduckgo` (default)

Scrapes `https://html.duckduckgo.com/html/`. Requires no key. May occasionally
return a block page, which surfaces as a `SearchProviderError`.

### `serpapi`

Uses the [SerpAPI](https://serpapi.com/) Google endpoint.

```bash
export WOSF_SEARCH_PROVIDER=serpapi
export WOSF_SERPAPI_KEY=your-key-here
```

| Variable | Purpose |
| --- | --- |
| `WOSF_SERPAPI_KEY` | SerpAPI API key (required for this provider) |

A missing key raises a `SearchProviderError` explaining which variable to set.

## Adding your own provider

A provider is any object with a `search(query: str) -> list[SearchHit]` method
(the `SearchProvider` protocol in `core/search/base.py`). Register a factory so
it can be selected by name:

```python
from wechat_open_source_finder.core.search.registry import register_provider

register_provider("my-provider", MyProviderClass)
```

Accept an injectable HTTP transport (`core/http.HttpTextTransport`) so the
parser can be tested offline against recorded responses, as the SerpAPI
provider does.
