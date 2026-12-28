---
name: gradient-public-market-portfolio-review
description: "Create a stock and ETF portfolio review or meeting brief. Triggers: 'review my Public Market Portfolio', 'what changed in my stock and ETF watchlist', 'check my portfolio Signal Fit'. For policy or rebalancing use gradient-public-market-policy-rebalance."
metadata:
  version: "1.0.0"
  style_contract: "2.3.0"
  group: "Public Market Portfolios"
  subject: "caller-owned stock and ETF portfolio"
  output: "review or meeting brief"
  menu_order: "10"
  modules: "publicMarketPortfolios,research"
  contracts: "public-market-portfolios"
  handoffs: "gradient-public-market-policy-rebalance"
  status: "core"
  summary: "Review stock and ETF exposures, filing changes, risk and Signal Fit."
---

# Public Market Portfolio Review

Use for monitoring one Public Market Portfolio. For an organization-level
Multi-Asset review, use `gradient-portfolio-review`; for policy of record,
model comparison, compliance or hypothetical trades, use
`gradient-public-market-policy-rebalance`.

Read `${CLAUDE_PLUGIN_ROOT}/shared/module-scope.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/public-market-portfolios.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/expected-return-sources.md`,
`references/data-map.md`, `references/review-template.md` and
`references/analysis-examples.md`.

1. Select the authorized organization and check capability and requested view access.
   Discover the subject with `list_public_market_portfolios`. Confirm an ambiguous
   saved portfolio selection. Use the canonical `record_kind: "example"` only for
   illustrative evaluation, never as the requested live subject. Use the exact
   illustrative disclosure from the shared contract on all affected output.
2. Read `holdings`, `changes` and `digest` from `get_public_market_portfolio`.
   Separate changed filings from missing baselines and cached unread alerts; do not
   acknowledge alerts or advance any baseline. Use optional
   `get_public_equity_fundamentals` or `get_public_equity_filing_evidence` only for
   a resolved, flagged holding when the user needs supporting issuer evidence.
3. Use `get_public_market_portfolio_analytics` for `exposure`, `relative_return`,
   `expected_statistics`, `drawdown_simulation` and `signal_fit`. Send the requested
   Signal Fit `dimension` supported by the loaded schema. Keep observed filings,
   current-weights replay, modeled USD CMA analytics excluding issuer-specific risk,
   and signal observations in separate sections. Preserve each coverage gap; for
   prices pending, honor `retry_after` and retry that exact read once.
4. Deliver the review or a concise meeting brief with the same evidence sections.
   Lead with what changed, what deserves attention, and what cannot be assessed.
   Use typed unavailable callouts when a lane lacks enough evidence.

Use the shared report style and one validated `report.json`. PDF is default; use
PPTX or both when requested. Validate the section order and evidence labels and run
the canonical QA renderer:

```text
python <skill>/scripts/validate_public_market_review.py report.json
python "${CLAUDE_PLUGIN_ROOT}/shared/qa_report.py" report.json --format <pdf|pptx|both> --out "<Portfolio> - Public Market Portfolio Review <YYYY-MM-DD>" --budget <skill>/references/layout-budget.json
```
