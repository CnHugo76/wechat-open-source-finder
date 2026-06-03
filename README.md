# WeChat Open Source Finder

[![CI](https://github.com/CnHugo76/wechat-open-source-finder/actions/workflows/ci.yml/badge.svg)](https://github.com/CnHugo76/wechat-open-source-finder/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

English | [简体中文](README.zh-CN.md)

WeChat Open Source Finder is an early-stage Python web tool for finding likely
public web sources behind WeChat articles.

Many Chinese-language technical posts are reposted or summarized through WeChat,
while the original public blog, documentation page, or project note can be hard
to trace. This project takes a WeChat article URL, title, or pasted text,
extracts high-signal search phrases, searches the public web, groups candidate
results by domain, and surfaces the most likely source pages.

## What it does

- Accepts a WeChat article URL, title, pasted content, and optional account name.
- Fetches readable text from URLs when a URL is provided.
- Extracts distinctive **Chinese and English** phrases and builds targeted
  search queries:
  - Chinese: quoted spans (`「」『』""''《》【】`), distinctive sentences, and an
    optional jieba keyword query.
  - English: product/project names and acronym phrases.
- Searches the public web through a **pluggable provider**: the default
  DuckDuckGo HTML scraper needs no API key, or switch to the official SerpAPI.
- Groups candidate pages by domain and ranks them with lightweight, explainable
  evidence.
- Exposes a small FastAPI web interface for manual investigation and a JSON API
  for programmatic use.
- Ships an offline evaluation harness that tracks source-matching quality on
  deterministic cases.
- Includes unit and integration tests for query building, search parsing,
  ranking, web reading, caching, and the app layer.

## Use cases

- Trace likely original sources for reposted WeChat technical articles.
- Help researchers and students verify source material.
- Find public blog posts or project notes related to a WeChat article.
- Build a small, auditable baseline for source-discovery experiments in the
  Chinese-language web ecosystem.

## Current status

This is an MVP. It is useful for manual source discovery, but it should not be
treated as a definitive plagiarism detector or attribution system. Search
results depend on public web indexing, article wording, and the availability of
the original source.

The current roadmap is focused on improving accuracy, test coverage,
documentation, and contributor friendliness.

## Quick start

Install dependencies with [uv](https://docs.astral.sh/uv/):

```bash
uv sync --extra dev
```

Run the local web app:

```bash
uv run uvicorn wechat_open_source_finder.app.main:create_app --factory --reload
```

Then open:

```text
http://127.0.0.1:8000
```

## JSON API

Besides the HTML form, results are available programmatically:

```bash
curl -X POST http://127.0.0.1:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"title": "文章标题", "content": "正文文本……"}'
```

The response is structured JSON: the decision, domain clusters, candidate hits,
and the queries used.

## Search providers

Searches run through a pluggable provider, selected by name or environment
variable:

```bash
export WOSF_SEARCH_PROVIDER=serpapi   # default is "duckduckgo"
export WOSF_SERPAPI_KEY=your-key-here
```

See [docs/providers.md](docs/providers.md) for built-in providers and how to add
your own.

## Evaluation

Track source-matching quality on offline cases:

```bash
uv run python -m wechat_open_source_finder.evaluation.runner
```

It reports top-1 domain accuracy, recall@5, and decision accuracy, and writes a
JSON report. See [docs/evaluation.md](docs/evaluation.md).

## Testing

Run the test suite, lint, and type checks:

```bash
uv run pytest
uv run ruff check src tests
uv run mypy src
```

## How it works

1. `input_resolver` normalizes the provided title, content, URL, and account
   name. When a URL is provided, `web_reader` attempts to fetch readable page
   text.
2. `query_builder` uses `phrase_extraction` to pull distinctive Chinese and
   English phrases and builds a small set of web search queries.
3. The selected search provider (`duckduckgo_html` by default, or `serpapi`)
   fetches and parses search results.
4. `domain_ranker` clusters search hits by domain and scores candidate source
   pages from the same shared phrase bank.
5. The FastAPI app renders the search form and ranked evidence; the JSON API
   returns the same outcome.

## Repository layout

```text
src/wechat_open_source_finder/
  app/                    FastAPI app, JSON API, templates, and static assets
  core/                   Input resolution, phrase extraction, query building,
                          ranking, caching, HTTP transport
  core/search/            Pluggable providers (base, registry, duckduckgo, serpapi)
  evaluation/             Offline evaluation harness and seed cases
tests/
  unit/                   Unit tests for core behavior
  integration/            App-level integration tests
  fixtures/               HTML/JSON fixtures for deterministic tests
```

## Roadmap

- Add more real-world evaluation cases and track source-matching quality.
- Add confidence explanations that are easier for users to inspect.
- Add a CLI for batch source-discovery runs and exportable results.
- Improve handling for pages that block simple HTTP readers.
- Improve the web UI for comparing candidate domains and evidence.

## Contributing

Contributions are welcome. The most helpful contributions right now are:

- Reproducible examples where the tool finds a wrong or weak candidate.
- Test fixtures for real source-discovery cases.
- Improvements to phrase extraction and ranking.
- Documentation improvements for setup and usage.

Please see [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
