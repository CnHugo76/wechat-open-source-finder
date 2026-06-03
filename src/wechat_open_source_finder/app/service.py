from __future__ import annotations

from wechat_open_source_finder.core.domain_ranker import rank_candidates
from wechat_open_source_finder.core.input_resolver import resolve_input
from wechat_open_source_finder.core.models import SearchHit, SearchOutcome
from wechat_open_source_finder.core.query_builder import build_queries
from wechat_open_source_finder.core.search.base import SearchProvider, SearchProviderError
from wechat_open_source_finder.core.search.registry import get_search_provider
from wechat_open_source_finder.core.web_reader import WebReader


class SearchService:
    def __init__(
        self,
        *,
        reader=None,
        search_client: SearchProvider | None = None,
        provider: str | None = None,
        provider_options: dict[str, object] | None = None,
    ) -> None:
        self.reader = reader or WebReader()
        self.search_client = search_client or get_search_provider(
            provider, **(provider_options or {})
        )

    def run(
        self,
        *,
        title: str,
        content: str,
        url: str,
        mp_name: str,
    ) -> SearchOutcome:
        resolved = resolve_input(
            title=title,
            content=content,
            url=url,
            mp_name=mp_name,
            reader=self.reader,
        )
        queries = build_queries(title=resolved.title, content=resolved.content)
        if not queries:
            return SearchOutcome(
                decision="not_found",
                domain_clusters=[],
                top_candidates=[],
                evidence=["No usable query could be extracted from the input."],
                queries_used=[],
            )

        all_hits: list[SearchHit] = []
        evidence = [
            f"Used {len(queries)} search queries.",
            f"Input source: {resolved.fetch_source}.",
        ]
        for query in queries:
            try:
                all_hits.extend(self.search_client.search(query))
            except SearchProviderError as exc:
                evidence.append(str(exc))

        outcome = rank_candidates(
            title=resolved.title,
            content=resolved.content,
            hits=all_hits,
        )
        outcome.queries_used = queries
        outcome.evidence = _dedupe(outcome.evidence + evidence)
        return outcome


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = " ".join((value or "").split())
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result

