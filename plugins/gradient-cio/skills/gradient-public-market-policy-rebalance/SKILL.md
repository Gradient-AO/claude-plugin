---
name: gradient-public-market-policy-rebalance
description: "Create a stock and ETF policy or hypothetical rebalance report. Triggers: 'check my Public Market Portfolio policy', 'show my stock portfolio policy history', 'compare to my equity model', 'simulate raising cash'. For monitoring use gradient-public-market-portfolio-review."
metadata:
  version: "1.0.0"
  style_contract: "2.3.0"
  group: "Public Market Portfolios"
  subject: "stock and ETF portfolio policy, model and rebalance"
  output: "policy and hypothetical rebalance report"
  menu_order: "20"
  modules: "publicMarketPortfolios,research"
  contracts: "public-market-portfolios"
  handoffs: "gradient-public-market-portfolio-review"
  status: "core"
  summary: "Check policy, compare models and test a hypothetical rebalance."
---

# Public Market Policy, Compliance & Hypothetical Rebalance

Use for a stock and ETF portfolio policy review, drafting a statement from saved
terms, checking approval history, comparing to a model or exploring hypothetical
trades. Do not write, approve, place, route or execute anything.

Read `${CLAUDE_PLUGIN_ROOT}/shared/module-scope.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/public-market-portfolios.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/expected-return-sources.md`,
`references/data-map.md`, `references/report-template.md` and
`references/analysis-examples.md`.

1. Select the authorized organization and check capability and requested view access.
   Call `list_public_market_portfolios`; confirm ambiguous live selection and use only
   the canonical `record_kind: "example"` for illustrative evaluation. Never replace
   a requested live record with the example.
2. Read `holdings`, `policy` and `policy_versions` with `get_public_market_portfolio`.
   Separate saved terms and their checks from the draft statement and approved
   snapshots. Keep `not_assessed` checks and reasons visible. Only report an approval,
   effective date or approver from returned evidence; a draft is not approved.
3. If relevant, call `get_public_market_portfolio_analytics` with `model_comparison`.
   Use the subject's saved model association by omitting `model_portfolio_id`, or
   resolve an explicit model to a same-owner/same-organization ID from the list.
   Never assume a different saved portfolio is the model if neither is resolved.
4. Run `rebalance_proposal` only when requested. Ask for the scenario mode, explicit
   USD account value and starting cash, cost in bps and any missing mode-specific input.
   Pass `mode: "to_target"`, `"to_band"` or `"raise_cash"` with `account_value_usd`,
   `starting_cash_usd`, and `trading_cost_bps`; pass `band_width_decimal` for band
   width when needed or `cash_raise_target_usd` for the requested cash raise.
   Include `model_portfolio_id` only for an explicitly resolved override when applicable.
   Show feasibility, post-trade cash and weights, costs and advisory checks separately
   from current compliance; include modeled CMA differences only when returned.
   Respect any unsupported leverage or missing-price result; never fill in trades,
   estimate taxes, or interpret the output as an order or recommendation.

Use the shared report style and one validated `report.json`. PDF is default; use
PPTX or both when requested. Disclose **Research only — hypothetical; not trade
instructions or a tax estimate** in the executive and rebalance sections. Use the
exact shared illustrative disclosure where applicable.

```text
python <skill>/scripts/validate_public_market_policy.py report.json
python "${CLAUDE_PLUGIN_ROOT}/shared/qa_report.py" report.json --format <pdf|pptx|both> --out "<Portfolio> - Public Market Policy and Rebalance <YYYY-MM-DD>" --budget <skill>/references/layout-budget.json
```
