# Portfolio Analytics, Public Market Portfolios, Investment Due Diligence and Allocation Strategy

Keep these modules separate in tool calls, analysis, sources, and report language.

## Capability and validation semantics

Use `product_entitlements` only for commercial licensing. Require and interpret
`capability_access_modes` as the capability-level access basis: `live`, `illustrative`, or `unavailable`.
`effective_capabilities` must agree with whether that mode is usable, while each tool row's `available` and
`access_mode` remain the final invocation decision. A false entitlement with an illustrative mode is bounded
evaluation access, never live client access.
Pass `get_gradient_capabilities.scope` as a coverage request object, for example
`{"view":"manager_diligence"}`, only when checking a supported coverage view, and preserve the returned
`scoped_coverage`. Omit `scope` for the all-surface capability summary used by setup and for Portfolio
Analytics, which has no coverage-scope view.

In validation, `not_applicable` means a check does not apply to the requested mode or returned evidence.
`not_run` means the check was applicable but lacked the requested evidence or could not execute. Neither is
a pass. Compact envelopes may omit passed checks, `not_applicable` checks, and advisory `not_run` checks;
preserve the separate `not_applicable`, `not_run`, and `checks_omitted` counts, and never infer that an
omitted check passed.

When a skill uses GRIP through `get_macro_signals`, check `sources.grip.availability.status` before using
current values or empty history. Preserve `availability.reasons`, `indexMetadata.degradationReasons`, and
`outlookMetadata.reason`; never turn unavailable history or outlook into zero or no change. For The Read,
preserve `coverage.sections.visuals`, `coverage.unavailable_visuals`, and
`coverage.omitted_visual_reasons`. Missing visuals are a typed evidence gap, not evidence that markets did not
move and not, by themselves, evidence that the publication is unavailable.

## Portfolio Analytics

Portfolio Analytics answers questions about a saved portfolio or Gradient's canonical illustrative portfolio.
It discovers a portfolio with `list_portfolios`, then uses its `portfolio_id` with
`get_portfolio_exposure`, `get_portfolio_structure`, `get_portfolio_historical_returns`,
`get_portfolio_attribution`, `get_portfolio_ex_ante_attribution`, and `check_portfolio_policy`.

Use Portfolio Analytics for holdings, allocation versus policy, realized portfolio performance, portfolio
factor and currency exposure, risk contribution, commitment pacing, liquidity, 13F look-through, governed
forward assumptions, and other portfolio-level questions. Request optional sections through
`get_portfolio_exposure.include`: `factor_currency_exposure`, `risk_contribution`, `commitment_pacing`,
`liquidity_scorecard`, and `lookthrough_13f`. Included chart-style sections preserve their chart item
payload, `render_hint`, and chart IDs where applicable. A Portfolio Analytics ID is not a shared
return-series ID.
Within `commitment_pacing`, `commitments-cashflow.metrics.cashflow_breakeven` is a governed cumulative
recovery fact with typed status and period. Preserve it as returned and never infer it from a positive
single-period flow or truncated rows. The include does not expose target-band Portfolio Drift or the
saved-portfolio forward relative-return distribution.
Historical attribution uses governed realized monthly evidence. Governed ex ante attribution uses current
saved-portfolio cohort weights and persisted expected returns. Selected-series outputs do not substitute for
either contract.

Every `get_portfolio_historical_returns` call must use a `fields` projection containing `portfolio`,
`filters`, `coverage`, `display`, and only the requested result sections. Preserve every returned section
coverage state and missing reason. When `coverage.status` is `partial`, state the coverage gap in the report.
When any missing reason is `no_subject_returns`, state that the selected portfolio has no subject return
history and do not substitute benchmark, commitment, or selected-series returns.
When a commitment comparison reports `not_yet_funded`, state that the commitment has no funded return
history; do not treat it as a zero return or omit the gap. The canonical illustrative history also contains
partial calendar years 2016 and 2026: label each from its returned `month_count`, `partial`,
`coverage_status`, and `missing_reason`, and never present either as a full-year return.
Do not request all historical-return result sections in one call. Request summary and benchmark-relative
sections together, then use bounded projected calls for `points` plus `cumulative_growth` and for `rolling`
plus `drawdown_series` when needed. Every projection retains the top-level `policy_benchmark` object. Set
`limit: 100` on every call so the
canonical portfolio's 69 commitment comparisons return in one response. Preserve
`benchmark_relative.commitments_total`, `commitments_returned`, `commitments_truncated`, and `has_more`; if
the result is unexpectedly truncated, disclose the returned count and omitted detail rather than presenting
the page as complete.
Drawdown is calculated over the selected request window and initializes its peak
at the first selected observation. Label filtered results as requested-window
drawdown, not since-inception drawdown.

For `get_portfolio_exposure.asset_classification` inputs, use the returned display name (for example,
`Fixed Income`) or its snake_case alias. Supported aliases are `public_equity`, `fixed_income`,
`private_equity`, `private_credit`, `real_estate`, `infrastructure`, `hedge_fund`, and `cash`.
Do not use broad sleeve labels such as `Alternatives` as asset classifications.
To resolve commitments assigned directly to a portfolio allocation, use the
exact `allocation_id` returned by the portfolio structure tool.
`page_totals` covers only the returned page. Use `portfolio_totals` for the filtered portfolio and only treat
it as complete when `complete: true`; classification rows live in `aggregates_by_asset_classification`.
Classification aggregates declare `scope: filtered_portfolio`. Interpret their `coverage.status` as
`available`, `partial`, or `unavailable`, retain `missing_reasons`, and do not infer complete coverage from
non-empty aggregate rows.
For fixed-income duration, spread duration, and yield, use the governed `fixed_income_metrics` on
complete `portfolio_totals` or the Fixed Income classification row when its `weighting_basis` is
`current_holding_nav_base`; zero spread duration is a valid observation. Do not read
`fixed_income_metrics` from non-fixed-income classification rows.
For null `as_of_date`, `market_value_base`, or `nav_base`, preserve the matching `null_reasons` value and do
not infer the missing channel from another field or treat a typed not-applicable reason as missing data.

## Public Market Portfolios

Public Market Portfolios is the caller-owned stock/ETF workspace in the selected organization.
Discover it with `list_public_market_portfolios`, then use `public_market_portfolio_id` with
`get_public_market_portfolio` and `get_public_market_portfolio_analytics`. Never substitute a
Multi-Asset Portfolio Analytics `portfolio_id` or a shared Analysis Inputs `series_id`. Pass the selected
`organization_id` on each Public Market Portfolio call. Brokerage-source metadata describes
provenance only; this read surface does not connect to a broker or execute orders.

The `publicMarketPortfolios` plan or pack is independent of `portfolio`. Discover the access
basis in the three capability maps and check the returned tool rows before invocation. On
`illustrative` access, use only the canonical Example Public Market Portfolio discovered by
`record_kind: "example"`. Label it **Illustrative, Gradient Maintained — demo data, not the client's holdings or managers**;
never silently substitute it for a requested live portfolio.

`relative_return` is a current-weights replay, not realized account performance.
`expected_statistics` and `drawdown_simulation` are modeled USD CMA analytics that exclude
issuer-specific risk, not account estimates or forecasts. `changes` and `digest` are read-only:
they never advance baselines or acknowledge alerts. `rebalance_proposal` is a hypothetical research
scenario, not an order, trade instruction, tax estimate, or supported leverage analysis.
Read `shared/contracts/public-market-portfolios.md` for view-specific evidence and coverage rules.

## Investment Due Diligence, Allocation Strategy and shared Analysis Inputs

These are independent licenses. In `product_entitlements`, `effective_capabilities`, and
`capability_access_modes`, `strategyLab` means **Investment Due Diligence only**.
`allocationStrategy` means **Allocation Strategy only**. Never infer one from the other or from
`portfolio`, `research`, a legacy `strategy_lab` name, or an available shared helper. If
`allocationStrategy` metadata is missing, the connector has not verified the split: report that
coverage as unverified, not as licensed or unlicensed.

- **Investment Due Diligence (`strategyLab`):** `get_strategy_lab_manager_comparison`
  (`manager-compare`), `get_strategy_lab_date_window_robustness` (`date-windows`), and
  `get_strategy_lab_private_markets_pme` (`private-markets-pme`, also requires Portfolio Analytics).
  `strategyLabFactorLoads` is an additional IDD capability, not a public MCP tool or an
  Allocation Strategy prerequisite. Named-manager evaluation is still on hold.
- **Allocation Strategy (`allocationStrategy`):** `get_strategy_lab_expected_statistics`
  (`expected-statistics`), `get_strategy_lab_relative_return` (`relative-return`),
  `get_strategy_lab_simulation` (`simulation`), and `get_strategy_lab_diversification`
  (`diversification`). Use a session from that workspace and domain, even if a legacy tool
  schema accepts an IDD session.
- **Shared inputs and helpers:** Either workspace may use authorized return-series inputs and
  the shared `get_strategy_lab_session` / `build_strategy_lab_session`,
  `get_strategy_lab_saved_scenarios`, and `save_strategy_lab_scenario` surfaces. Where advertised,
  `list_manager_return_series` is also a shared input reader, not permission to run the held
  manager-evaluation workflow. Before a call, verify the requested domain's capability **and**
  the tool row and installed schema. Use the
  exact domain when building, listing/loading, or saving. The current public scenario schema
  supports `simulation` and `relative-return`, both Allocation Strategy. A shared helper's
  availability does not grant those domains to an IDD-only caller. A scenario save also needs
  live access, the appropriate write permission, and the tool's confirmation flow.

For live selected-series analysis:

1. Confirm the organization, the domain's live capability, and the builder/evaluator tool rows
   with `get_gradient_capabilities`. For separately requested selected-series analysis, use
   `list_manager_return_series` only when available with live access in the selected organization.
   If its schema has no organization selector, use it only when the connector's authorization
   context is bound to that organization. Otherwise obtain the exact saved series ID from the
   user's Analysis Inputs workspace. The `get_return_series` point-read form (`series_kind` and `series_id`)
   is **not** a list/search of imported series; it reads a known benchmark, commitment,
   synthetic or macro series. Do not treat a
   commitment read, a benchmark ID, a name match, or the demo set as discovery of the
   organization's imported returns.
2. Select an authorized `series_id`, then call `get_strategy_lab_session` with the selected
   `organization_id` and domain (for example, Allocation Strategy's `expected-statistics` with
   `return_series_ids`). For benchmark-relative domains, also supply the
   domain-specific benchmark input from the loaded schema. Never include a `portfolio_id`
   for selected-series domains; there is no saved-portfolio bridge.
3. Check `status`, coverage, and the input IDs/provenance. When the selected inputs
   are usable, pass the returned `strategy_lab_session_ref` to the matching
   `get_strategy_lab_*` tool in the same organization and domain. Pass `organization_id` where
   advertised; otherwise keep the connector's authorization context on the same organization.
   If the evaluator does not
   advertise references, build with `envelope: "full"`. Pass any complete inline
   `strategy_lab_session` unchanged. Do not send `return_series_ids` with a
   reference or session, or substitute a demo if a live series is unavailable.

For illustrative analysis, check usable access for the specific workspace and its tool rows, then
discover the named `strategy_lab_core` demo set through `get_benchmarks`. For a selected-series computation, pass the advertised `series_id`
values as `return_series_ids`. For a separate builder-only smoke test, pass the advertised `demo_set_id`
alone; use `envelope: "minimal"` when the installed schema supports it. A legacy
connector's minimal inline response may not be usable for compute. Never send `demo_set_id` and `return_series_ids`
together. Do not present those results as organization-owned series. Never describe selected-series results as portfolio
holdings, policy compliance, or realized portfolio performance. Preserve series labels,
identifiers, source basis and observation dates; a response retrieval date is not a series
observation date.

Private-markets PME is a separate builder domain: it resolves an eligible commitment
with `portfolio_id`, `commitment_id`, and `benchmark_id`, not selected return-series IDs.

If no matching session or return series exists, keep selected-series analysis optional and write
`Not available — no return series selected` where the report template requires a row.

## Demo-data expectations

Non-entitled organizations may receive governed illustrative access. Portfolio Analytics and Public
Market Portfolios use distinct canonical examples; the selected-series workflows use the named demo set and its own
return-series IDs. Do not join any module's demo records to client holdings, managers, or decisions.

For `record_kind: example`, `access_mode: illustrative`, or `provenance.data_scope.kind: illustrative`, use
the exact label **Illustrative, Gradient Maintained — demo data, not the client's holdings or managers** on
the cover, in the first affected section, and in every affected source row. Never describe illustrative data
as client-authorized or live.
