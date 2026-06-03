# Roadmap

This roadmap tracks the next practical steps for turning the MVP into a more
useful open source source-discovery tool.

## Done in 0.2.0

- [x] Improve query generation for Chinese and mixed-language articles.
- [x] Support optional official search API providers (SerpAPI).
- [x] Track matching quality across a case set (evaluation harness).
- [x] Add versioned releases and changelog entries.
- [x] Add exportable results for programmatic review (JSON API).

## Near term

- Add more real-world evaluation cases with known expected source pages.
- Make ranking evidence clearer in the web UI.
- Document known limitations and common false-positive cases.

## Medium term

- Add a small CLI for batch source-discovery runs.
- Improve handling for pages that block simple HTTP readers.
- Expand provider coverage (additional official search APIs).

## Long term

- Explore multilingual phrase extraction.
- Build a reusable benchmark for Chinese-language source discovery.
- Support contributor-maintained test cases for source-matching failures.
