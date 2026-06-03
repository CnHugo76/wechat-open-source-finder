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
- Builds several targeted search queries from distinctive article phrases.
- Searches DuckDuckGo HTML results without requiring a search API key.
- Groups candidate pages by domain and ranks them with lightweight evidence.
- Exposes a small FastAPI web interface for manual investigation.
- Includes unit and integration tests for query building, search parsing,
  ranking, web reading, and the app layer.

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

## Testing

Run the test suite:

```bash
uv run pytest
```

Run lint checks:

```bash
uv run ruff check src tests
```

## How it works

1. `input_resolver` normalizes the provided title, content, URL, and account
   name. When a URL is provided, `web_reader` attempts to fetch readable page
   text.
2. `query_builder` extracts distinctive phrases and builds a small set of web
   search queries.
3. `duckduckgo_html` fetches and parses DuckDuckGo HTML search results.
4. `domain_ranker` clusters search hits by domain and scores candidate source
   pages.
5. The FastAPI app renders the search form and ranked evidence for inspection.

## Repository layout

```text
src/wechat_open_source_finder/
  app/                    FastAPI app, templates, and static assets
  core/                   Input resolution, query building, ranking, search
tests/
  unit/                   Unit tests for core behavior
  integration/            App-level integration tests
  fixtures/               HTML fixtures for deterministic tests
```

## Roadmap

- Add more real-world evaluation fixtures and track source-matching quality.
- Improve phrase extraction for Chinese and mixed Chinese/English technical
  articles.
- Add confidence explanations that are easier for users to inspect.
- Support configurable search providers for users who want official APIs.
- Add release notes and versioned changelogs.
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
