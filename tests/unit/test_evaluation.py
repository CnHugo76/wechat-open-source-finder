from wechat_open_source_finder.evaluation.dataset import (
    EvalCase,
    RecordedResponse,
    case_from_dict,
    load_cases,
)
from wechat_open_source_finder.evaluation.runner import (
    CaseResult,
    compute_metrics,
    evaluate_case,
)


def _result(
    *,
    name: str,
    expected_domain: str,
    predicted_domain: str,
    expected_decision: str,
    predicted_decision: str,
    top_domains: list[str],
) -> CaseResult:
    return CaseResult(
        name=name,
        expected_domain=expected_domain,
        predicted_domain=predicted_domain,
        expected_decision=expected_decision,
        predicted_decision=predicted_decision,
        top_domains=top_domains,
    )


def test_compute_metrics_ignores_unsourced_cases_for_domain_accuracy() -> None:
    results = [
        _result(
            name="hit",
            expected_domain="a.com",
            predicted_domain="a.com",
            expected_decision="high_confidence",
            predicted_decision="high_confidence",
            top_domains=["a.com", "b.com"],
        ),
        _result(
            name="miss",
            expected_domain="c.com",
            predicted_domain="b.com",
            expected_decision="possible",
            predicted_decision="possible",
            top_domains=["b.com", "c.com"],
        ),
        _result(
            name="negative",
            expected_domain="",
            predicted_domain="",
            expected_decision="not_found",
            predicted_decision="not_found",
            top_domains=[],
        ),
    ]

    metrics = compute_metrics(results)

    assert metrics["cases"] == 3
    assert metrics["sourced_cases"] == 2
    # Only one of two sourced cases has the right top-1 domain.
    assert metrics["top1_domain_accuracy"] == 0.5
    # The missed case still has its source within the top 5.
    assert metrics["recall_at_5"] == 1.0
    # All three decisions match.
    assert metrics["decision_accuracy"] == 1.0


def test_compute_metrics_handles_empty_input() -> None:
    metrics = compute_metrics([])

    assert metrics["cases"] == 0
    assert metrics["top1_domain_accuracy"] == 0.0


def test_evaluate_case_runs_full_pipeline_deterministically() -> None:
    case = EvalCase(
        name="demo",
        title="向量检索框架的设计",
        content="我们开源了「混合检索」框架，支持稠密向量与稀疏关键词的多路召回。",
        expected_domain="tech.example-source.com",
        expected_decision="possible",
        responses=[
            RecordedResponse(
                when_query_contains="混合检索",
                hits=[
                    {
                        "title": "混合检索框架架构解析",
                        "url": "https://tech.example-source.com/posts/hybrid",
                        "snippet": "介绍混合检索的多路召回。",
                    }
                ],
            )
        ],
    )

    result = evaluate_case(case)

    assert result.predicted_domain == "tech.example-source.com"
    assert result.in_top_k


def test_seed_cases_load_and_parse() -> None:
    cases = load_cases()

    names = {case.name for case in cases}
    assert {"hybrid_retrieval", "no_public_source"} <= names


def test_case_from_dict_defaults() -> None:
    case = case_from_dict({"name": "minimal"})

    assert case.title == ""
    assert case.expected_decision == "not_found"
    assert case.responses == []
