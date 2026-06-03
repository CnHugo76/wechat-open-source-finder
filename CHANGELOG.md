# Changelog

## 0.2.0

- Added Chinese phrase extraction (quoted spans, distinctive sentences, optional
  jieba keywords) so pure-Chinese WeChat articles produce usable search queries.
- Made candidate ranking Chinese-aware and removed the hardcoded English phrase
  bank, deriving reference phrases from the shared extraction module.
- Added a pluggable search-provider interface and registry, selectable via the
  `WOSF_SEARCH_PROVIDER` environment variable.
- Added an optional SerpAPI search provider (`WOSF_SERPAPI_KEY`).
- Added a JSON API endpoint (`POST /api/search`) and a result serializer.
- Added optional TTL expiry to the file cache.
- Added an offline evaluation harness with seed cases and quality metrics
  (top-1 domain accuracy, recall@5, decision accuracy).
- Added a CI pipeline (ruff, mypy, pytest with coverage on Python 3.11/3.12),
  a Simplified Chinese README, and provider/evaluation docs.

## 0.1.0

- Initial MVP FastAPI app for finding likely public sources behind WeChat article
  clues.
- Added URL/content input resolution, query generation, DuckDuckGo HTML search
  parsing, domain clustering, and ranked evidence.
- Added unit and integration tests for the core workflow.
