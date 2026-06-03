# Contributing

Thanks for your interest in WeChat Open Source Finder.

This project is still early, so the best contributions are small, reproducible,
and easy to review.

## Development setup

Install dependencies:

```bash
uv sync --extra dev
```

Run tests:

```bash
uv run pytest
```

Run lint checks:

```bash
uv run ruff check src tests
```

Run the local app:

```bash
uv run uvicorn wechat_open_source_finder.app.main:create_app --factory --reload
```

## Good first contributions

- Add a failing test fixture for a source-discovery case.
- Improve README examples or setup instructions.
- Make ranking explanations clearer.
- Improve phrase extraction for Chinese technical articles.
- Report search-provider parsing failures with the returned HTML shape.

## Pull request guidelines

- Keep pull requests focused on one issue or behavior change.
- Add or update tests when changing ranking, parsing, or query-building logic.
- Avoid large refactors unless they directly support the change.
- Include a short explanation of the case you tested manually.

## Reporting issues

When reporting a search-quality issue, include:

- The input type: title, URL, pasted content, or a combination.
- The expected source if you know it.
- The top result returned by the tool.
- Any public page that can be used as a test fixture.
