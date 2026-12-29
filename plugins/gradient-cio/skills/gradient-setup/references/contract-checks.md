# Connector contract checks

Validate `contracts.json` before running probes. The connector must satisfy
service version 0.12.0, compatibility epoch 4, 5, or 7, and the shared active-tool
catalog at `${CLAUDE_PLUGIN_ROOT}/shared/public-tools.json`. It must report `strategyLab`
(Investment Due Diligence) and `allocationStrategy` (Allocation Strategy) separately in all
three capability maps.

## Probe sets

- `standard`: 3 Core readiness reads.
- `full`: 32 additional Core reads.
- `optional`: 5 private-markets PME probes (one paginated fixture lookup and
  two builder/compute pairs), outside minimum readiness and not run by default.
- `construction-private-markets`: 1 mode-specific holdings read.
- `portfolio-import-governed`: 11 schema-driven import calls.
- `public-market-portfolios`: 13 example-only read probes, outside minimum readiness and off by default.

Do not probe Blocked or Paused workflows. The capabilities summary probe
checks the advertised hold without invoking diligence tools. The GRIP probe
checks that availability reasons are delivered, not that today's reading is
publishable. See `references/contracts/grip-interpretation.md`.

The full historical returns probe checks projection on the managed example
portfolio. For a public-data field discovery example with no portfolio,
see `shared/contracts/mcp-evidence-and-analytics.md`. Do not require additive
per-view catalogs or new eligibility hints from every epoch-4 connector.
Both realized-attribution probes use the same `coverage.selected_end_date`
returned by `portfolio_returns_summary` and request 12 trailing months.
Verify that the managed example reports 12 required and 12 observed periods
and that both windows end on that selected month. Do not hard-code a date or
substitute the response retrieval date.

The selected-series demo probes cannot certify organization-owned series access.
When separately verifying live series on authorized data, use the installed
schema and `shared/module-scope.md`; never save private responses or IDs to
the public repository.

- **Allocation Strategy:** Check usable `allocationStrategy` and the matching tool rows.
  Use the advertised demo manager and benchmark `series_id` values for the expected-statistics
  builder; pass its returned session unchanged to compute.
- **Investment Due Diligence:** Check usable `strategyLab` and the builder row. The separate
  date-windows smoke test uses only the returned `demo_set_id` with `envelope: "full"`, as
  declared in the manifest. Do not use its session for compute or send both input forms together.

An available shared builder is not evidence that both domains can run. Skip a probe whose
workspace or tool is unavailable; report it as **not run**, not as a failure of the other workspace.
Argument resolution checks those prerequisites against `capabilities_summary.json` from the
selected organization and exits 2 when access is unavailable.

## Optional PME diagnostics

Verify Portfolio Analytics (`portfolio`) and Investment Due Diligence (`strategyLab`) access
and the builder/evaluator tool rows before running this set. Allocation Strategy alone does not
permit the `private-markets-pme` session. Use the canonical example for setup diagnostics.
Resolve `strategy_pme_exposure` against the selected organization and sample
portfolio. Use this dedicated, unfiltered `get_portfolio_exposure` call; the
fixed-income `portfolio_exposure` probe cannot establish PME fixture readiness.
Save the first response as `strategy_pme_exposure.json`, then use
`--next-page` in place of `--resolve-args` (with the same probe ID and response
directory). If it emits JSON arguments, call the tool again with the returned
`cursor` and save `strategy_pme_exposure.2.json`, `.3.json`, and so on. Stop at
the first `pme_ready: true` in returned page and row order. Use its
`commitment_id` and the selected `portfolio_id` unchanged for both builders,
with each builder's own diagnostic benchmark.

A successful search with no eligible commitment is **not run** for both
builder/compute pairs; invalid pages, broken pagination, and tool errors
are failures, not evidence that no fixture exists. When a builder is
unavailable, fails provenance validation, or has no session, record the
builder failure (including any reason, error code, HTTP status, and request
ID) and do not call its dependent compute. Each compute requires
`has_sufficient_data: true`. These diagnostics do not change Core readiness.

## Optional Public Market Portfolios diagnostics

Use the selected `organization_id` on discovery and every dependent read.
Verify usable `publicMarketPortfolios` capability and the installed view
schemas, and check any view-specific scope (filing changes/digest require
`public-equity:read`). Save the list as `public_market_example.json`.
Argument resolution selects the unique `record_kind: "example"` row with
`access_mode: "illustrative"`, not the first row or an assumed UUID. If the
live list has no example, record **not run** for the diagnostic; do not
open saved holdings or substitute a live record. An illustrative list with no
canonical example is a contract failure.

Run the resolved read probes and validate the saved responses. Verify each
skill's `illustrative` mode with `--validate-mode`: `gradient-public-market-portfolio-review`
and `gradient-public-market-policy-rebalance`. The rebalance probe uses a fixed
hypothetical USD scenario and the example's saved model association. Pricing
pending honors `retry_after` and allows only one retry.

A probe may pass with a specifically allowed typed unavailable reason: e.g.,
example filing baselines or policy approval history do not exist. Preserve
the reason in the report. An unavailable route is not a successful data result;
an untyped missing field, a failed call, or fabricated example approval is not
a contract pass. This set never verifies live holdings, pricing or approvals.

## Expected-return provenance checks

The relevant probes carry temporary governed provenance metadata until the MCP
returns explicit fields:

- `portfolio_policy`: `return_source=user`,
  `weight_basis=policy_targets`;
- `portfolio_ex_ante_attribution`: `return_source=user`,
  `weight_basis=current_actual`;
- `portfolio_ex_ante_attribution_cma_implied`: `return_source=cma_implied`,
  `weight_basis=current_actual`;
- CMA `portfolio_analytics`: `return_source=cma_implied`,
  `weight_basis=policy_targets` for the governed policy-weight probe.

Validate the response fields listed by each probe, preserve returned bases, and
never blend sources.

## Execution

Resolve chained arguments with:

```text
python <skill>/scripts/check_contract.py --resolve-args <contracts.json> <probe_id> <response-directory> [--organization-id <selected-id>]
```

For probes that use an organization, a sole returned organization is safe to use when the user has not named one. When several are returned, pass the selected ID explicitly; never reorder the saved organization response or use the first row as the default. Check the returned organization on capability and portfolio responses before running dependent probes.

Validate each saved response with:

```text
python <skill>/scripts/check_contract.py <contracts.json> <probe_id> <response.json>
```

Keep dependency responses alongside the response being checked, or supply
`--responses-dir <response-directory>` so the checker can compare builder
provenance to the resolved request IDs. `--next-page` reports `PASS` when a
fixture is found, `NOT RUN` (exit 2) when coverage is exhausted without one,
and `FAIL` (exit 1) on an error.

Validate mode-specific requirements (capability-only without `response-directory`, or runtime-verified when `response-directory` is supplied) with:

```text
python <skill>/scripts/check_contract.py --validate-mode <contracts.json> <skill> <mode> <capabilities.json> [<response-directory>]
```

Record pass, fail, or not run with error code, HTTP status, request ID, and
response as-of date. Setup never commits an import and never performs a
rollback. `rollback_portfolio_import_bundle` is reserved for a separately
confirmed bundle-rollback request with the exact destination-after digest.
