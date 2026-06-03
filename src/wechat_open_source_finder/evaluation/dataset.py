"""Evaluation case format and loading.

A case captures an article (title + content), the recorded search responses it
should produce, and the ground-truth source domain/decision. Recording the
responses keeps evaluation fully offline and deterministic.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from wechat_open_source_finder.core.models import SearchHit

CASES_DIR = Path(__file__).with_name("cases")


@dataclass(slots=True)
class RecordedResponse:
    """Hits returned for any generated query containing ``when_query_contains``."""

    when_query_contains: str
    hits: list[dict[str, str]] = field(default_factory=list)


@dataclass(slots=True)
class EvalCase:
    name: str
    title: str
    content: str
    expected_domain: str
    expected_decision: str
    responses: list[RecordedResponse] = field(default_factory=list)


class RecordedSearchClient:
    """Deterministic search client that replays a case's recorded responses."""

    def __init__(self, responses: list[RecordedResponse]) -> None:
        self.responses = responses

    def search(self, query: str) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for response in self.responses:
            if response.when_query_contains in query:
                hits.extend(
                    SearchHit(
                        query=query,
                        title=hit.get("title", ""),
                        url=hit.get("url", ""),
                        snippet=hit.get("snippet", ""),
                    )
                    for hit in response.hits
                )
        return hits


def case_from_dict(data: dict) -> EvalCase:
    return EvalCase(
        name=data["name"],
        title=data.get("title", ""),
        content=data.get("content", ""),
        expected_domain=data.get("expected_domain", ""),
        expected_decision=data.get("expected_decision", "not_found"),
        responses=[
            RecordedResponse(
                when_query_contains=response["when_query_contains"],
                hits=response.get("hits", []),
            )
            for response in data.get("responses", [])
        ],
    )


def load_cases(directory: Path | None = None) -> list[EvalCase]:
    directory = directory or CASES_DIR
    cases = [
        case_from_dict(json.loads(path.read_text(encoding="utf-8")))
        for path in sorted(directory.glob("*.json"))
    ]
    return cases
