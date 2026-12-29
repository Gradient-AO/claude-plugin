---
name: gradient-portfolio-review
description: "Create a portfolio monitoring review for a board or committee. Triggers: 'review our total portfolio', 'prepare a quarterly portfolio review', 'monitor portfolio risks'. For a decision memo use gradient-decision-ic-memo."
metadata:
  version: "1.0.0"
  style_contract: "2.3.0"
  group: "Portfolio reports"
  subject: "total portfolio"
  output: "review"
  menu_order: "10"
  modules: "portfolio,research,allocationStrategy,strategyLab"
  contracts: "portfolio"
  handoffs: "gradient-portfolio-attribution,gradient-decision-ic-memo"
  modes: "brief,comprehensive"
  status: "core"
  summary: "Review portfolio performance, policy, exposures, risk and liquidity."
---

# Portfolio review

Before using any expected return, excess return, or Sharpe ratio, read `references/contracts/expected-return-sources.md` and apply its return-source, weight-basis, comparison, and risk-free-rate labels.

For every historical attribution response, apply the **Portfolio return reconciliation gate** in `${CLAUDE_PLUGIN_ROOT}/shared/contracts/portfolio-attribution.md` before drafting or rendering the review.

Use for periodic total-portfolio monitoring without a requested trade, vote, or
recommendation. Default to a 6–8 page brief; use the 15–20 page comprehensive
mode for full, detailed, deep-dive, or board-book requests. Base name:
**"<Portfolio> - Portfolio Review <YYYY-MM-DD>"**.

## Non-negotiable rules

- A `record_kind: example` or illustrative scope uses the exact label
  **Illustrative, Gradient Maintained — demo data, not the client's holdings or managers**
  in `meta.data_scope_banner`. Keep `meta.title` equal to the portfolio name;
  never append the illustrative label or call the example the user's portfolio.
- Every number comes from cited evidence and carries `[S#]`. Preserve returned
  periods, units, coverage, partial labels, reasons, formulas, and as-of dates.
- Every plotted block carries a source tag that resolves to the source row for
  the exact returned payload digest. Plot returned points only; do not derive
  chart series locally.
- Missing, blocked, or optional evidence is typed unavailable/not licensed,
  never zero or inferred compliance.
- Monitoring analysis may raise neutral considerations but never recommends a
  trade, allocation, manager action, or vote. This skill never writes.

## 1. Scope and route

Resolve organization, capabilities, portfolio, period, audience, and mode; ask
at most one question. Use the latest completed month/quarter/year end.
Portfolio-unlicensed access may use only the illustrative record and makes the
report Partial.

Before tool selection read `${CLAUDE_PLUGIN_ROOT}/shared/module-scope.md`; before exact calls
read `references/data-map.md#calls-arguments-and-the-fields-used`. Read
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/mcp-evidence-and-analytics.md` before collecting any
Portfolio Analytics response and apply its field-level evidence, publication,
bulk-matrix, server-analytics, identity, and compatibility rules.

## 2. Collect

Collect capabilities, portfolio, allocation tree, historical returns
(including benchmark growth, calendar years, drawdown and rolling sections),
policy, exposure, and applicable benchmark. Brief attribution/charts are
optional; comprehensive mode also collects governed attribution, chart-style
exposure includes, look-through, liquidity, forward assumptions,
and requested context. For brief Outlook, request the returned 10Y–2Y and
10Y–3M histories when the macro-conditions series option is available.
Use `get_capital_market_assumptions` `view: "portfolio_analytics"` for any
mapped supplied-weight forward portfolio statistics; never weight CMA rows or
calculate covariance risk or risk contribution locally.

For chart-style evidence, read `${CLAUDE_PLUGIN_ROOT}/shared/chart-data.md` just before use:
request only the needed `get_portfolio_exposure.include` values, preserve every
returned chart item, `render_hint`, and chart ID unchanged, and disclose
`truncated: true`.

For comprehensive collection and optional selected-series calls, read
`references/data-map.md#comprehensive-mode-collection`. Gate simulation, expected statistics and
relative return on `allocationStrategy`, and date-window robustness on `strategyLab`. Check the
shared builder and evaluator tool rows, and keep each session in its own workspace and domain.
Selected-series diagnostics never replace saved-portfolio attribution.

Retry only once when `retryable: true`. Record error code/request ID and
continue. Entitlement errors are Not licensed, not outages.

## 3. Assess

Use returned performance, governed policy status, exposure aggregates,
fixed-income aggregates, attribution, liquidity, and forward-assumption bases
without local recomputation. Read `${CLAUDE_PLUGIN_ROOT}/shared/writing-standards.md` and
`references/analysis-examples.md` only before drafting analysis.

In both modes, run the shared Historical standard periods projection before
using `standard_periods`. Use figures only from rows with
`coverage_status: available`; keep other periods as `Not available —
<missing_reason>`. Apply this equally to executive tiles and performance charts.

Title `check_portfolio_policy.return_objective` **Return objective on user
assumptions** and label it `return_source=user`,
`weight_basis=policy_targets`. Add a separate CMA-basis line from
`get_capital_market_assumptions` `portfolio_analytics` on policy targets.

If a policy limit numerically equals the current actual weight or policy target,
do not call it a breach. Label the row **limit basis unverified** until a
distinct governed limit basis is returned.

When historical returns and attribution provide different benchmark returns for
the same period, show both as **policy benchmark entity** and **linked segment
composite**. Never select one silently.

Signal: breach for any policy Breach; otherwise watch for policy Watch or
underperformance evidenced over both 1Y and 3Y (never infer it from an
unavailable period); otherwise satisfactory; insufficient
when returns and allocation are unavailable. Preserve policy `not_assessed`.
The level sets colour only: write `signal.label` as a plain sentence naming the
finding ("One asset class near its policy limit"), never "1 on watch".
Completeness is used versus expected sources for the selected mode and appears
in the sources appendix, not on the cover.

## 4. Build, validate, deliver

Read `references/review-template.md` immediately before building either mode.
Brief mode follows its exact Summary, Performance, Allocation, Look-through,
Risk, Outlook, Coverage, and applicable Appendix sequence. Comprehensive mode
follows its exact comprehensive order. Keep unavailable sections.

Read `${CLAUDE_PLUGIN_ROOT}/shared/report-style.md` only before JSON construction/rendering.
Set `meta.mode` to `brief` or `comprehensive`; do not add a root
`review_mode`. Then run these commands in order against the same JSON.
Fix validation failures before running QA:

```text
python <skill>/scripts/validate_review.py report.json
python "${CLAUDE_PLUGIN_ROOT}/shared/qa_report.py" report.json --format <pdf|pptx|both> --out "<Portfolio> - Portfolio Review <YYYY-MM-DD>" --budget <skill>/references/layout-budget.json
```

PDF is default; explicit slide wording selects PPTX; `both`/`board pack`
selects both. Inspect the QA contact sheet and reconcile figures to saved evidence.
QA and fact-check failures block delivery. Return three lines (status, top
item, watch count) plus files.

## 5. Handoffs

- Focused historical and governed ex ante attribution →
  `gradient-portfolio-attribution`.
- A rebalance, allocation, manager, or committee decision →
  `gradient-decision-ic-memo`.
- A recurring quarterly run → offer scheduling only when asked, confirm timing,
  and keep the task read-only.
