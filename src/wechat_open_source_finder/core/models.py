from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal
from urllib.parse import urlparse


Decision = Literal["high_confidence", "possible", "not_found"]


@dataclass(slots=True)
class SearchHit:
    query: str
    title: str
    url: str
    snippet: str
    domain: str = field(init=False)

    def __post_init__(self) -> None:
        parsed = urlparse(self.url)
        self.domain = parsed.netloc.lower()


@dataclass(slots=True)
class DomainCluster:
    domain: str
    hits: list[SearchHit]
    matched_queries: list[str]
    score: float
    reasons: list[str]


@dataclass(slots=True)
class SearchOutcome:
    decision: Decision
    domain_clusters: list[DomainCluster]
    top_candidates: list[SearchHit]
    evidence: list[str]
    queries_used: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ReadResult:
    title: str
    content: str
    fetch_source: str
    final_url: str


@dataclass(slots=True)
class ResolvedInput:
    title: str
    content: str
    url: str
    mp_name: str
    fetch_source: str

