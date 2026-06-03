# Evaluation harness

The evaluation harness measures source-matching quality on a fixed set of
offline cases, so changes to query building or ranking can be checked against
known-good examples instead of live search.

## Running it

```bash
uv run python -m wechat_open_source_finder.evaluation.runner
```

This prints a summary table and writes a JSON report to
`runtime/evaluation/report.json`.

## Metrics

| Metric | Meaning |
| --- | --- |
| `top1_domain_accuracy` | Share of sourced cases whose top-ranked domain is the expected source |
| `recall_at_5` | Share of sourced cases whose expected source appears in the top 5 domains |
| `decision_accuracy` | Share of all cases whose decision matches the expected decision |

Domain metrics are computed only over cases that declare a ground-truth
`expected_domain`; negative cases (no public source) still count toward
`decision_accuracy`.

## Case format

Cases live in `src/wechat_open_source_finder/evaluation/cases/*.json`. Each case
records the article text, the expected source, and the search responses to
replay — keeping every run deterministic and offline.

```json
{
  "name": "hybrid_retrieval",
  "title": "向量检索框架的设计与实践",
  "content": "我们开源了「混合检索」框架……",
  "expected_domain": "tech.example-source.com",
  "expected_decision": "high_confidence",
  "responses": [
    {
      "when_query_contains": "混合检索",
      "hits": [
        {
          "title": "混合检索框架架构解析",
          "url": "https://tech.example-source.com/posts/hybrid-retrieval",
          "snippet": "深入介绍混合检索的多路召回与重排序设计。"
        }
      ]
    }
  ]
}
```

A `responses` entry replays its `hits` for any generated query that contains
`when_query_contains`. Set `expected_domain` to `""` for a negative case that
should resolve to `not_found`.

## Adding a case

1. Create a new `cases/<name>.json` file with the article and the expected
   source.
2. Record the search responses your provider would return for the distinctive
   queries (a query fragment plus the candidate pages).
3. Re-run the harness and confirm the case behaves as expected.

Contributions of real-world failure cases are especially valuable — see
[CONTRIBUTING.md](../CONTRIBUTING.md).
