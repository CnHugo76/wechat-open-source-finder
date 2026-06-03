"""Run the evaluation harness and report source-matching quality.

Executes the full pipeline (query building -> recorded search -> ranking) over a
set of offline cases and reports top-1 domain accuracy, recall@5, and decision
accuracy. Run with ``python -m wechat_open_source_finder.evaluation.runner``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from wechat_open_source_finder.app.service import SearchService
from wechat_open_source_finder.evaluation.dataset import (
    EvalCase,
    RecordedSearchClient,
    load_cases,
)

TOP_K = 5


class _UnusedReader:
    def read(self, url: str) -> object:  # pragma: no cover - cases always supply content
        raise AssertionError("evaluation cases must provide content, not a URL")


@dataclass(slots=True)
class CaseResult:
    name: str
    expected_domain: str
    predicted_domain: str
    expected_decision: str
    predicted_decision: str
    top_domains: list[str]

    @property
    def domain_correct(self) -> bool:
        return bool(self.expected_domain) and self.predicted_domain == self.expected_domain

    @property
    def in_top_k(self) -> bool:
        return bool(self.expected_domain) and self.expected_domain in self.top_domains

    @property
    def decision_correct(self) -> bool:
        return self.predicted_decision == self.expected_decision


def evaluate_case(case: EvalCase) -> CaseResult:
    service = SearchService(
        reader=_UnusedReader(),
        search_client=RecordedSearchClient(case.responses),
    )
    outcome = service.run(title=case.title, content=case.content, url="", mp_name="")
    top_domains = [cluster.domain for cluster in outcome.domain_clusters[:TOP_K]]
    predicted_domain = top_domains[0] if top_domains else ""
    return CaseResult(
        name=case.name,
        expected_domain=case.expected_domain,
        predicted_domain=predicted_domain,
        expected_decision=case.expected_decision,
        predicted_decision=outcome.decision,
        top_domains=top_domains,
    )


def compute_metrics(results: list[CaseResult]) -> dict[str, float]:
    # Domain metrics only make sense for cases that have a ground-truth source.
    sourced = [r for r in results if r.expected_domain]
    return {
        "cases": len(results),
        "sourced_cases": len(sourced),
        "top1_domain_accuracy": _ratio(r.domain_correct for r in sourced),
        "recall_at_5": _ratio(r.in_top_k for r in sourced),
        "decision_accuracy": _ratio(r.decision_correct for r in results),
    }


def run(cases: list[EvalCase]) -> dict:
    results = [evaluate_case(case) for case in cases]
    return {
        "metrics": compute_metrics(results),
        "cases": [_case_to_dict(result) for result in results],
    }


def _ratio(flags) -> float:
    flags = list(flags)
    return round(sum(1 for flag in flags if flag) / len(flags), 3) if flags else 0.0


def _case_to_dict(result: CaseResult) -> dict:
    return {
        "name": result.name,
        "expected_domain": result.expected_domain,
        "predicted_domain": result.predicted_domain,
        "domain_correct": result.domain_correct,
        "in_top_5": result.in_top_k,
        "expected_decision": result.expected_decision,
        "predicted_decision": result.predicted_decision,
        "decision_correct": result.decision_correct,
    }


def _format_report(report: dict) -> str:
    metrics = report["metrics"]
    lines = [
        "Evaluation report",
        "=================",
        f"cases:               {metrics['cases']}",
        f"top-1 domain acc.:   {metrics['top1_domain_accuracy']:.1%}",
        f"recall@5:            {metrics['recall_at_5']:.1%}",
        f"decision accuracy:   {metrics['decision_accuracy']:.1%}",
        "",
        f"{'case':24} {'expected':28} {'predicted':28} dom dec",
    ]
    for case in report["cases"]:
        lines.append(
            f"{case['name'][:24]:24} "
            f"{case['expected_domain'][:28]:28} "
            f"{case['predicted_domain'][:28]:28} "
            f"{'ok' if case['domain_correct'] else '..':>3} "
            f"{'ok' if case['decision_correct'] else '..':>3}"
        )
    return "\n".join(lines)


def main() -> None:
    report = run(load_cases())
    print(_format_report(report))

    out_path = Path.cwd() / "runtime" / "evaluation" / "report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
