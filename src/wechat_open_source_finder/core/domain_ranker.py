from __future__ import annotations

from collections import defaultdict
from urllib.parse import urlparse

from wechat_open_source_finder.core.models import (
    Decision,
    DomainCluster,
    SearchHit,
    SearchOutcome,
)
from wechat_open_source_finder.core.phrase_extraction import (
    clean_text,
    extract_chinese_phrases,
    extract_named_phrases,
    extract_parenthetical_phrases,
    extract_quoted_phrases,
)

PATH_BONUS_MARKERS = ("blog", "docs", "developer", "post", "article")


def rank_candidates(title: str, content: str, hits: list[SearchHit]) -> SearchOutcome:
    if not hits:
        return SearchOutcome(
            decision="not_found",
            domain_clusters=[],
            top_candidates=[],
            evidence=["No search results matched any query."],
        )

    phrase_bank = _reference_phrases(title, content)
    grouped: dict[str, list[SearchHit]] = defaultdict(list)
    for hit in hits:
        grouped[hit.domain].append(hit)

    clusters: list[DomainCluster] = []
    for domain, domain_hits in grouped.items():
        reasons: list[str] = []
        score = 0.0

        unique_queries = sorted({hit.query for hit in domain_hits if hit.query})
        if len(unique_queries) >= 2:
            score += 2.0
            reasons.append(f"matched by multiple queries ({len(unique_queries)})")
        elif unique_queries:
            score += 0.5
            reasons.append("matched by at least one query")

        if len(domain_hits) >= 2:
            score += 1.0
            reasons.append(f"{len(domain_hits)} results landed on the same domain")

        for hit in domain_hits:
            hit_score, hit_reasons = _score_hit(hit, phrase_bank)
            score += hit_score
            reasons.extend(hit_reasons)

        clusters.append(
            DomainCluster(
                domain=domain,
                hits=sorted(domain_hits, key=lambda item: item.title),
                matched_queries=unique_queries,
                score=round(score, 2),
                reasons=_dedupe(reasons),
            )
        )

    clusters.sort(key=lambda cluster: (-cluster.score, cluster.domain))
    top_candidates = [hit for cluster in clusters for hit in cluster.hits][:5]
    evidence = [f"Top domain {clusters[0].domain} scored {clusters[0].score}."]
    decision = _decide(clusters)
    return SearchOutcome(
        decision=decision,
        domain_clusters=clusters,
        top_candidates=top_candidates,
        evidence=evidence,
    )


def _score_hit(hit: SearchHit, phrase_bank: list[str]) -> tuple[float, list[str]]:
    score = 0.0
    reasons: list[str] = []
    haystack = f"{hit.title} {hit.snippet}".lower()

    matched_phrases = [phrase for phrase in phrase_bank if phrase.lower() in haystack]
    if matched_phrases:
        phrase_bonus = min(2.0, 0.7 * len(matched_phrases))
        score += phrase_bonus
        reasons.append(f"title/snippet matched {len(matched_phrases)} source phrases")

    path = urlparse(hit.url).path.lower()
    if any(marker in path for marker in PATH_BONUS_MARKERS):
        score += 0.4
        reasons.append("URL path looks like a publish surface")

    return score, reasons


def _reference_phrases(title: str, content: str) -> list[str]:
    """Derive the distinctive phrases a true source page is likely to share.

    Built from the same extraction the query builder uses, so ranking and
    querying agree on what counts as high-signal — including Chinese quoted
    names and distinctive sentences, not just Latin product names.
    """
    phrases: list[str] = []
    if cleaned_title := clean_text(title):
        phrases.append(cleaned_title)
    phrases.extend(extract_parenthetical_phrases(content))
    phrases.extend(extract_named_phrases(content))
    phrases.extend(extract_quoted_phrases(content))
    phrases.extend(extract_chinese_phrases(content))
    return _dedupe(phrases)


def _decide(clusters: list[DomainCluster]) -> Decision:
    top = clusters[0]
    runner_up = clusters[1] if len(clusters) > 1 else None
    gap = top.score - runner_up.score if runner_up else top.score
    if len(top.matched_queries) >= 2 and top.score >= 4.0 and gap >= 1.0:
        return "high_confidence"
    if top.score >= 1.0:
        return "possible"
    return "not_found"


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = _clean(value)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        result.append(normalized)
    return result


def _clean(value: str) -> str:
    return " ".join((value or "").split())

