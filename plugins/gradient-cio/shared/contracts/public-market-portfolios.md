# Public Market Portfolios: evidence and analytics contract

## Select and retain evidence

Select one organization from `list_organizations`; ask if multiple match or none was
chosen among multiple authorized organizations. Verify `get_gradient_capabilities` for
that organization. Check `publicMarketPortfolios` across `product_entitlements`,
`capability_access_modes`, and `effective_capabilities`, and confirm access on the three
tool rows. Inspect the installed schemas for the requested views; legacy discovery alone
does not prove expanded view support. Use `organization_id` on all three public tools.
They require `portfolio:read`; `changes` and `digest` additionally require
`public-equity:read`. Report a missing filing scope for those views without treating
it as an absence of filing changes or blocking independent checks.

Discover `public_market_portfolio_id` via `list_public_market_portfolios` in that scope.
Confirm the live choice if ambiguous; select the canonical demo only by `record_kind:
"example"` and verify its `access_mode: "illustrative"`; don't assume list order or invent
an ID. Preserve list assessments for missing prices, policy breaches, unread changes and
incomplete weights, plus capacity and brokerage-source data where returned. These are
summaries, not substitutes for detailed evidence or proofs that an assessment ran.

Check `truncation` before treating a result as complete. Use `envelope: "full"`
when the report needs omitted evidence, or follow the advertised continuation
with the same selection and arguments. Counts on the first page are not a count
of the holdings, changes, or trades actually delivered on that page.

For each claim, retain tool/view, selected organization and subject, record kind, access
mode, holdings revision, data's as-of date, basis, units, coverage and exact reason code.
Keep quote, filing, signal, and assumptions dates separate from retrieval time. Do not mix
holding-dependent values across revisions; refresh the affected views if the portfolio
changes between reads. Preserve typed `partial`, `unavailable`, `not_assessed` and null
outcomes; give their reasons and affected counts/weights. Missing evidence is not zero,
unchanged, compliant, or a confirmed lack of holdings. Use observation dates, not a report
date, to label comparable data. Reuse shared expected-return and metric guidance;
presentation conversions are fine, recomputing missing governed metrics is not.
In the sources appendix, use the connector's returned payload digest when present.
If the connector omits it, hash the exact locally retained response file with SHA-256
and identify it as a local evidence digest, not a connector validation receipt. Keep
private evidence files out of the report bundle and the public repository.

## View semantics

- **`holdings` and `exposure`:** distinguish saved shares, values and decimal weights.
  Keep invested, residual cash and borrowing separate; preserve unmapped classifications
  and distinguish weights as a fraction of invested assets from weights as a fraction of NAV.
- **`changes` and `digest`:** separate observed changes, missing/changed baselines, and
  unavailable coverage. Only say “no observed changes” for the assessed scope/window.
  Cite filing observations with their source dates/links. Do not advance baselines,
  acknowledge unread items, or treat a cached digest alert as a current policy test.
- **`relative_return`:** current-weights replay versus the configured benchmark over
  the returned observation window, not realized holdings history or account returns.
  Preserve benchmark, observation count, tracking-error annualization, relative drawdown
  sign, and an unavailable information ratio with its reason. `*_decimal` denotes
  a fraction (0.03 = 3%); `period_active_return_pp` is already in percentage points.
- **`expected_statistics` and `drawdown_simulation`:** report modeled USD CMA statistics,
  assumption set/release, regime, horizon, sizing or financing basis, fallback beta coverage
  and simulation sample size where returned. Issuer-specific risk is excluded. Keep
  drawdowns signed; describe the p95 tail using the returned loss convention. Never treat
  simulated recovery probability as a forecast or past account recovery.
- **`signal_fit`:** preserve the requested `dimension`, observation date, lookback, covered
  weight and unmapped/unsupported weight. Signal scores describe fit to the supplied
  Equity Signal Board snapshot, not issuer returns or stand-alone buy/sell signals.
- **`policy` and `policy_versions`:** separate saved terms, observed/current checks and their
  assessment basis, and the policy of record. Preserve exact thresholds, observed values,
  `not_assessed` reasons, draft/approved state, version/revision and effective/review dates.
  Name an approver only from returned approval evidence. A previous approved snapshot does
  not approve a changed draft; an illustrative policy is not proof of any approval.
- **`model_comparison`:** use an authorized same-scope saved model only. Keep invested and NAV
  weights distinct and report the returned deltas, overlap, one-way turnover and unmapped gaps.
  The model is a reference, not a holdings update or an approved target unless evidenced.
- **`rebalance_proposal`:** require an explicit account value and starting cash (USD)
  and trading-cost assumption (bps). Use the requested mode and mode-specific inputs; pass a
  model override only after resolving it in the same scope. Preserve quote vintage, sizing
  basis, signed hypothetical trades, costs, residual cash, post-trade weights, assumptions
  and any feasibility or coverage gaps. Separate advisory post-trade checks and modeled
  CMA deltas from saved-policy compliance. Withhold an executable interpretation: nothing
  was placed, changed, or approved; no taxes were modeled. Do not propose leverage.

If `backend_code` is `mcp_public_market_portfolio_prices_pending` (or its public error code
is `portfolio_prices_pending`), honor the returned `retry_after`, repeat the identical read
at most once, then retain the error/coverage gap and continue with independent evidence.
Do not conflate pricing pending, authorization errors, and typed data unavailability.
