# MCP evidence and analytics contract

Use this contract for every GradientCIO response in Portfolio Analytics reports.

## Response evidence

- Require `response_semantics.schema_version: "mcp-response-semantics/v2"`. Retain `field_metadata`, `disclosures`, `evidence`, `sections`, and `numeric_display` with the source response.
- Treat each `field_metadata` JSONPath as governing the matching payload field, including wildcard paths. Preserve its status, missing reason, value origin, basis, method, lineage, validation, uncertainty, rights, and disclosure IDs.
- Never turn unavailable, unvalidated, failed, restricted, or review-required metadata into a supported public claim. Do not invent a basis, uncertainty range, source, validation result, or publishing permission.
- Before external publication, omit fields whose `rights.public_marketing_status` is `restricted`; route `review_required` fields for review; include returned attribution for `attribution_required` fields; and reproduce every applicable disclosure from `response_semantics.disclosures`.
- Record release ID, source IDs, source as-of, refresh cadence, validation status, public-marketing status, and payload digest in the report's source evidence. Field-level metadata takes precedence over payload-level shorthand.
- Preserve `validation.status`, `validation.display_label`, and per-check `checks[].display_label` from the connector response. Failed checks with `severity: "advisory"` use `display_label: "Note"` (`validation.status: "passed_with_warnings"` with `display_label: "Passed with notes"`), never `"Failed"`.
- Disclose `organization` (`id` and `name`) and `organization_context.selection_basis` on organization-scoped tool responses and error envelopes so multi-organization users can verify the active workspace.

## Discover fields before projecting

Load the installed input schema for the exact tool and view. For example, in
the selected workspace call `get_gradient_capabilities` with:

```json
{"organization_id":"<selected organization ID>","detail":"full","tools":["get_capital_market_assumptions"]}
```

In the matching tool row, look for `field_discovery[]` and the matching `view`;
use `projectable_fields`, `example.arguments`, and `example.response_keys`
when supplied. Treat these additive fields as optional. On epoch 4 a bounded
unprojected call is the fallback for seeing actual response keys. For example,
these requests use public market data only:

```json
{"view":"baseline","envelope":"full","per_page":1}
```

In the `get_capital_market_assumptions` response, look for `items`,
`release`, `quality_receipt`, and `response_semantics`. For a smaller follow-up,
select the needed fields and keep the evidence metadata:

```json
{"view":"baseline","envelope":"full","per_page":1,"fields":["items","release","quality_receipt","response_semantics"]}
```

Check `truncation.field_projection` when returned: `requested`,
`delivered_top_level_fields`, `omitted_top_level_fields`, and `unknown_fields`
describe selection, not page or size truncation. An intentionally omitted
field is not a missing data point. Correct unknown selectors using the
advertised field list, returned validation detail, or the bounded
unprojected response; do not turn an empty projection into a data claim.
Keep cursor/offset continuation separate from field selection. For a report,
retrieve complete semantics/lineage for the fields you cite.

## Capital-market assumptions

Load the current `get_capital_market_assumptions` schema before calling it.

- Baseline: retain `return_basis_detail`, dated currency composition and `usd_share`, cash-rate currency and field, currency-factor semantics, expected-return and volatility uncertainty, and canonical economic risk inputs. Preserve `quality_receipt.overall_status` (`validated`, `unvalidated`, `degraded`, or `blocked`), `quality_flags`, and `publication.notices`; when `quality_receipt.overall_status` is not `validated` or `quality_flags` are non-empty, disclose those governance flags in the report and source appendix. Disclose the risk-free anchor rate, instrument, publisher, source URL, and as-of date from `risk_free_rate`.
- Correlations: when the complete selected factor matrix is needed, call `view: "correlations"`, `delivery: "full_matrix"`, `matrix_format: "dense"` with at most 40 unique factor IDs. Retain `estimation_metadata`, matrix date, weekly governed frequency, daily/weekly/monthly `equity_credit_sensitivity`, factor proxy construction, uncertainty, anomaly flags, validation, `count`, `total_count`, and coverage. Never assemble a complete matrix from partial pages.
- Regime: retain the blending formula, persistence interpretation, effective horizon weights, application order, special-correlation override precedence, matrix-validation requirement, current regional regime probabilities and as-of coverage, and endorsed stresses. Use only returned endorsed shocks; do not invent rate, duration, spread, or factor shocks.
- Supplied weights: call `view: "portfolio_analytics"` with one to 20 unique factor weights summing to 1 and optional `assumption_set_id`, `regime_id`, and `risk_basis: "economic"`. Use returned expected excess and total return, risk-free rate, volatility, Sharpe ratio, marginal and Euler risk contributions, `analytics.risk_basis`, channels, formula version, and reconciliation error. Do not locally calculate portfolio return, covariance risk, or risk contribution when this view is available.
- Currency translation: request the investor base currency and use the returned factor currency-composition vectors, `volatility_vs_base`, asset-class-specific asset/FX correlations, bilateral sign convention, and base-translated FX correlation matrix. For unhedged variance, use `q = C' w` and the served composition-aware covariance formula; never apply one full-notional scalar FX term to every factor.

## Portfolio and benchmark identity

- Preserve `total_count` separately from the returned page count on list and screen responses.
- From portfolio structure, retain portfolio purpose, policy model version/effective date/last-change date, `holdings_are_illustrative`, `policy_weights_publishable`, canonical factor mappings, and Gradient proxy flags. A designed policy can have publishable policy weights and illustrative holdings; preserve both flags and the returned data scope.
- For policy-model exposure, request `include_context.basis: "policy_targets"` with `factor_currency_exposure`; verify target weights sum to 100% and fixed income is present before citing the result.
- From benchmark responses, retain `benchmark_id`, `name`, `slug`, `asset_class`, `geo_class`, the effective proxy ticker (`effective_proxy_ticker`), and the `proxy_limitation` disclosure so a caller can choose a benchmark from the first catalog page without a follow-up detail read. Also retain market-data versus simulated/derived origin, derivation metadata, validation status, currency basis/exposures, and license tier. A benchmark name alone does not establish that it is observed, validated, publishable, or an endorsed proxy, nor that its proxy matches the target geography; use `proxy_limitation` to flag a geographic stand-in.
- Use the canonical returned sleeve-to-factor mapping. Do not infer a factor from a sleeve label. If a mapping is absent or marked proxy, disclose that fact and preserve its validation status.

## Historical standard periods

For `get_portfolio_historical_returns`, `standard_periods[]` is governed by each
row's own `coverage_status`, not the overall response, section status, or the
presence of a numeric field. Show portfolio returns, benchmark returns, excess
returns, and risk figures only for rows whose `coverage_status` is exactly
`available`. For other rows, keep the period label and show
`Not available — <missing_reason>`; if the reason is an object use its message
or code. If metadata is absent, say so. Omit those values from tiles, tables,
rankings, comparisons, narrative, and chart marks; keep the reason in the
nearby text or a coverage row. Do not use zero, trailing observations, another
series, or an adjacent period to fill the gap. A benchmark comparison also
requires the row's `policy_benchmark_coverage_status: available`.

Before drafting with this section, save the original response as source
evidence and run the shared projection against the connector data object:

```text
python "${CLAUDE_PLUGIN_ROOT}/shared/standard_periods.py" historical-returns.json
```

Use the projected rows as the only input for standard-period claims and copy
those rows into `report.json` at `meta.standard_periods_by_source.S#` under the
source tag for that response (for example `S3`). The report checks reject
unguarded rows there. `null` means the section was not returned; disclose the
source's section-level missing reason rather than inventing individual rows.
Keep the source digest tied to the original response. This rule does not
reclassify `calendar_years`, rolling, or `benchmark_relative` rows; apply
their own coverage and basis metadata.

## Compatibility

If the connector advertises an MCP service version below `0.11.0`, treat the expanded evidence and server-analytics contract as unavailable. Keep the relevant report sections typed unavailable or use an older explicitly documented governed result; do not recreate the missing fields locally.
