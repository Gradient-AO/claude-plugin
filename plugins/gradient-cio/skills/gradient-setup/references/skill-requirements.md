# Skill requirements (tools and modules)

Use with `get_gradient_capabilities` to rate each skill. "Required" tools must be entitled, available and healthy
for **Ready**. Missing optional tools that extend the skill give **Partial**. When `availability_reason` is
`manager_diligence_product_hold` or `support_policy` marks `manager-diligence` as `held`, rate the workflow
**Paused by product policy** (`Not assessed — operational diligence paused`), even when `entitled` is true and
`available` is false; never rate a held capability **Not licensed**. When `entitled` is true and `available` is
false because `scoped` is false, `missing_oauth_scopes` is non-empty, or `availability_reason` is
`oauth_scope_required`, rate **Not ready — missing OAuth scope** and name the scope to grant on reconnect
(summary rows may omit `availability_reason`, so check `missing_oauth_scopes` directly). An unavailable required
tool otherwise gives **Not ready** with the returned error code, HTTP status and request ID. A required tool that
is not entitled gives **Not licensed**: name the module.

Modules (from `list_organizations.licensed_modules` and `capabilities`): `firmFundDiligence`, `research`,
`macroDesk`, `gradientSignals`, `portfolio`, `publicMarketPortfolios`, `strategyLab` (Investment Due
Diligence), `allocationStrategy` (Allocation Strategy).

Before rating any skill, validate the top-level `minimum_connector_contract` in `contracts.json`. The
connector must advertise service version 0.12.0 or newer, compatibility epoch 4, 5, or 7, every required tool, and
the split capability keys in all three coherent capability maps. Epoch support alone does not establish support
for the licensing split. The contract's required probes must remain internally valid. A
connector-contract failure is **Not ready**: stop before running skills or probes, request a connector update
or reconnect, and do not substitute local calculations.

Epoch 5 publishes monetary amounts as decimal strings in major currency units.
Keep them as decimal values when preparing reports, using the currency declared
by the response schema. Epoch 4 may send JSON numbers for the same fields.
Neither representation changes a null amount into zero.

Interpret access in this order: `product_entitlements` reports the commercial license,
`capability_access_modes` reports each capability's `live`, `illustrative`, or `unavailable` access basis,
and `effective_capabilities` must equal whether that mode is not `unavailable`. The matching tool row's
`available` and `access_mode` remain the final invocation decision. A false entitlement with
`capability_access_modes.<capability>: "illustrative"` is evaluation access, not live licensed access.

| Status | Skill | Produces | Required tools | Optional tools | Module(s) |
|---|---|---|---|---|---|
| Core | gradient-portfolio-lens | Portfolio Lens canvas and social copy | get_capital_market_assumptions (`portfolio_analytics`, `allocation_frontier`, `allocation_regimes`; inline weights only) | get_macro_signals, get_cma_consensus_check, list_assumption_sets | research |
| Core | gradient-signal-spotlight | Signal Spotlight canvas and social copy | get_macro_signals | get_macro_conditions, get_macro_calendar | gradientSignals |
| Core | gradient-tactical-dashboard | Tactical Dashboard canvas and social copy | get_macro_signals, get_capital_market_assumptions | get_the_read, get_macro_conditions, get_macro_calendar, get_regional_research | gradientSignals, research |
| Core | gradient-ask-gradient | Ask Gradient canvas and social copy | get_macro_signals, get_capital_market_assumptions | check_portfolio_policy, get_portfolio_exposure, get_the_read, get_macro_conditions, get_macro_calendar, get_regional_research, get_public_equity_fundamentals (single-issuer research only), get_public_equity_filing_evidence | gradientSignals, research |
| Core | gradient-portfolio-review | Brief or comprehensive portfolio review PDF | list_portfolios, get_portfolio_structure, get_portfolio_exposure, check_portfolio_policy, get_portfolio_historical_returns | get_portfolio_attribution, get_benchmarks, get_macro_signals, get_capital_market_assumptions, list_assumption_sets; selected-series diagnostics by workspace in comprehensive mode | portfolio |
| Core | gradient-public-market-portfolio-review | Stock/ETF portfolio review or meeting brief | list_public_market_portfolios, get_public_market_portfolio (`holdings`, `changes`, `digest`), get_public_market_portfolio_analytics (`exposure`, `relative_return`, `expected_statistics`, `drawdown_simulation`, `signal_fit`) | get_public_equity_fundamentals, get_public_equity_filing_evidence; filing-change views require `public-equity:read` | publicMarketPortfolios, research |
| Core | gradient-public-market-policy-rebalance | Stock/ETF policy, model and hypothetical rebalance report | list_public_market_portfolios, get_public_market_portfolio (`holdings`, `policy`, `policy_versions`), get_public_market_portfolio_analytics (`model_comparison`, `rebalance_proposal`) | — | publicMarketPortfolios, research |
| Core | gradient-portfolio-attribution | Single or compare-lanes attribution PDF | list_portfolios, get_portfolio_structure, get_portfolio_historical_returns, get_portfolio_attribution, get_portfolio_ex_ante_attribution | get_benchmarks, list_assumption_sets | portfolio |
| Core | gradient-allocation-study | Total-plan or sleeve allocation study | list_portfolios, get_portfolio_structure, get_portfolio_exposure, check_portfolio_policy, get_portfolio_historical_returns, get_portfolio_attribution, get_capital_market_assumptions | get_private_markets_holdings, get_cma_consensus_check, list_assumption_sets; Allocation Strategy: get_strategy_lab_simulation, get_strategy_lab_expected_statistics, get_strategy_lab_diversification, get_strategy_lab_saved_scenarios, save_strategy_lab_scenario (only for separately requested and confirmed saves) | portfolio, research; allocationStrategy optional |
| Core | gradient-liquidity-pacing | 6–10 page liquidity and pacing PDF | check_portfolio_policy, get_portfolio_exposure, get_private_markets_holdings, get_capital_market_assumptions | — | portfolio |
| Core | gradient-decision-ic-memo | IC memo PDF | list_portfolios, get_portfolio_structure, get_portfolio_exposure, check_portfolio_policy, get_portfolio_historical_returns, get_portfolio_attribution, get_capital_market_assumptions | Allocation Strategy: get_strategy_lab_expected_statistics, get_strategy_lab_relative_return; Investment Due Diligence: get_strategy_lab_date_window_robustness, get_strategy_lab_manager_comparison; shared get_return_series and session builder | portfolio, research; allocationStrategy and strategyLab optional |
| Blocked | gradient-manager-evaluation | Single, fit or named-manager comparison PDF | — | — | Product limitation: eligible live manager return-series discovery unavailable (`manager_return_series_discovery_unavailable`); known-ID point reads and analytics do not prove complete readiness |
| Core | gradient-idd-private-markets-pme | Private-markets PME PDF or typed unavailable result | list_portfolios, get_portfolio_exposure, get_benchmarks, get_strategy_lab_session, get_strategy_lab_private_markets_pme | get_private_markets_holdings | portfolio, strategyLab |
| Core | gradient-portfolio-import | Governed import preview / UI handoff | get_portfolio_import_capabilities, get_portfolio_import_schema, start_portfolio_import_session, stage_private_market_holding_records, stage_portfolio_import_records, resolve_portfolio_import_entities, confirm_portfolio_import_mappings, preview_portfolio_import, commit_portfolio_import, get_portfolio_import_session, list_portfolio_import_runs | rollback_portfolio_import_bundle for an explicit bundle rollback request only | portfolio (Requires import scope: `portfolio:import`) |
| Core | gradient-menu | In-chat grouped command catalog | none | — | — |
| Core | gradient-setup | Readiness PDF | list_organizations, get_gradient_capabilities | Active Core probes only | — |
| Core | gradient-risk-pulse | Risk Pulse canvas and social copy | get_macro_signals | get_macro_conditions, get_macro_calendar | gradientSignals |
| Paused | gradient-odd-report | ODD report | — | — | Operational diligence on hold (`manager_diligence_product_hold`) |
| Paused | gradient-odd-ddq-reconcile | DDQ reconciliation | — | — | Operational diligence on hold (`manager_diligence_product_hold`) |
| Paused | gradient-odd-manager-monitor | Monitoring digest | — | — | Operational diligence on hold (`manager_diligence_product_hold`) |

Public-equity peer comparison is not supported. Single-issuer fundamentals are
optional for Ask Gradient and are not part of the setup readiness probes.

Public Market Portfolios is independent of Multi-Asset Portfolio Analytics, Investment Due Diligence,
and Allocation Strategy.
Check the `publicMarketPortfolios` entitlement, capability mode, effective flag, and matching
tool rows in the selected organization. Then check the installed view schemas. Do not assume
connector compatibility guarantees these views, or infer access from the `portfolio` license.

- **Live:** with the tools and requested views available, report live access; distinguish
  capability readiness from untested saved-data readiness. Missing save/model/price
  prerequisites or view-specific scopes affect the requested evidence, not the base license.
- **Illustrative:** label **Evaluation — Illustrative, Gradient Maintained — demo data, not the client's holdings or managers**.
  Run the optional `public-market-portfolios` probe set on request for the canonical example
  only. A typed unavailable result can verify an example contract without verifying data
  coverage or live access.
- **Unavailable:** rate **Not licensed** only when the organization lacks the plan/pack
  and has no illustrative access. Missing OAuth scope, unsupported view, missing capability
  metadata (e.g. older connectors), or a licensed but unavailable tool is **Not ready**;
  state the blocker. Never request saved Public Market Portfolio holdings during setup.

Rate Investment Due Diligence (`strategyLab`) and Allocation Strategy (`allocationStrategy`)
independently in the selected organization. Report commercial license and usable access separately,
including any bounded evaluation. Shared Analysis Inputs and session helpers are available to callers
with usable access to either workspace when the tool row permits it; every session or scenario domain
still requires the capability of its owning workspace. Use `shared/module-scope.md` to select the
capability and domain. Never offer an IDD workflow on Allocation Strategy access alone.

## MCP evidence and analytics expansion

Service version 0.12.0 adds governed freshness, canonical metric IDs,
caller-aware discovery, compact anomaly rows, and uniform list pagination.
Treat `provenance.source_as_of` and `provenance.freshness.status` as the data
vintage; request-time `as_of` and `retrieved_at` are not freshness evidence.
Compare Sharpe, active return, tracking error, and drawdown values across tools
only when their `metric_glossary.version`, metric ID, frequency, annualization,
benchmark/risk-free basis, and sign convention agree; read
`gradient://contracts/metric-glossary` for the canonical definitions. For list responses,
preserve `pagination.has_more`, `next_cursor`, `total_count`, and `sort_order`;
never infer continuation from the returned row count.

Service version 0.11.0 adds response-semantics v2 field metadata to governed
responses. Portfolio Analytics skills must preserve each field's basis,
uncertainty, release/source lineage, validation, public-marketing rights and
disclosure IDs. Setup verifies the disclosure catalog and field metadata;
`restricted` values must not be published, `review_required` values require
review, and `attribution_required` values retain the returned attribution.

Full discovery allocation recipes use `numericTransformOwner: backend_analytics`.
Setup still accepts the deprecated `server` spelling for older connectors during
the compatibility window. Both refer to the Gradient backend or analytics service,
never the MCP gateway. Optional `computed_by` values describe the expected producer
of a step's calculation, not execution provenance.

`get_capital_market_assumptions` is a required connector tool. The full probe
set verifies:

- baseline return/currency/cash basis, dated non-fallback currency composition
  and USD share, uncertainty, canonical economic risk inputs, refresh and total
  counts;
- one-call bounded dense correlations with weekly governance, daily/monthly
  sensitivity, factor proxy construction, composition-aware FX inputs,
  confidence, anomaly flags, matrix validation and complete coverage;
- backend-computed supplied-weight return, risk and Euler risk contribution
  with marginal contribution, the canonical economic risk basis, formula
  version and reconciliation;
- model-detected regional regime probabilities, coverage, freshness and as-of
  dates.

Skills also request policy-target factor/currency exposure when reviewing
designed models and verify target weights reconcile with fixed income present.
Skills retain CMA regime blending, persistence, special-correlation
application and endorsed stresses; portfolio purpose/model version/change
dates, illustrative-holdings/publishable-policy flags and canonical factor
mappings/proxy flags; benchmark origin, derivation,
validation, currency exposure and license tier; and total counts on screens.
These fields must remain unavailable when the connector does not return them.
Never recreate them or substitute local portfolio calculations.

Use `get_gradient_capabilities.scope` for bounded readiness checks and preserve
the returned `scoped_coverage`. Manager evaluation remains blocked by a product
limitation until the connector can discover an eligible live manager return
series. Successful point reads, compare calls, or relative-return calls for
already-known IDs do not prove complete readiness. This is separate from
standalone analysis on authorized, selected organization-owned series (see
`shared/module-scope.md`) and must not be reported as a connection, OAuth, or
setup failure. The demo probes verify only illustrative session building and expected-statistics compute; they
do not prove live series discovery, access, or compute. Do not assign a
resumption date for blocked or paused skills unless a confirmed date is
supplied.

When `product_entitlements.firmFundDiligence` is true while `support_policy` marks
`manager-diligence` as `held` (`manager_diligence_product_hold`), report that the
organization is commercially licensed for `firmFundDiligence` but operational diligence
workflows (`gradient-odd-report`, `gradient-odd-ddq-reconcile`, `gradient-odd-manager-monitor`)
remain Paused by product policy (`effective_capabilities.firmFundDiligence = false`).
Never bypass the product hold.

For Portfolio Analytics commitment pacing, the first `commitment_pacing` chart item is
`commitments-cashflow` and must return `metrics.cashflow_breakeven.{status,period,value}`. The metric is
cumulative and survives row truncation; do not infer it from a positive single-period flow. The include
does not provide target-band Portfolio Drift.

For private-markets PME, verify tool access for both Portfolio Analytics (`portfolio`) and Investment
Due Diligence (`strategyLab`); Allocation Strategy does not grant PME. Separate those checks from
portfolio-specific qualifying inputs: `get_portfolio_exposure` must return each exposure's `pme_ready` and
`cash_flow_coverage` fields (`status`, `reason`, `first_flow_date`, `last_flow_date`, `flow_count`).
When PME tools are available but a commitment has `pme_ready: false`, report the returned
`cash_flow_coverage.reason` (`not_drawdown_commitment`, `commitment_fund_not_linked`,
`commitment_fund_cash_flows_unavailable`, or `commitment_fund_cash_flows_empty`) as a
data prerequisite rather than a connector or licensing failure. Benchmark or
builder unavailability must retain its own reason. A probe that stops at an
unavailable builder does not verify a usable PME result. The live
`get_strategy_lab_session` PME path is strict: send
`domain: "private-markets-pme"` with `portfolio_id`, `commitment_id`, and `benchmark_id`; do not substitute
`demo_set_id` or `return_series_ids`. Setup probes request `envelope: "full"` where they assert or replay an
inline `strategy_lab_session`, so the probes work with both inline and reference-capable connectors.
Each `get_strategy_lab_private_markets_pme` result must preserve
`cash_flow_series`, `multiples_series`, `pme_series`, and `irr_series`, including each series' `status`,
`date_basis`, `currency`, `method`, `payload_digest`, and `points`. Benchmark comparisons must preserve
`benchmark_window_return`.

For `gradient-portfolio-import`, all eleven required tools must be advertised
and available with `scoped: true`, and the selected source connector must be client-authorized. `portfolio:import` is advertised but not granted by default. If missing, report **Not ready — the current authorization lacks `portfolio:import`** and use the [connector's opt-in instructions](https://guides.gradientcio.com/guides/data-exchanges/claude-connector-setup#enable-portfolio-import-in-claude); do not suggest an unchanged reconnect.
The public connector catalog (`shared/public-tools.json`, `scope: "plugin_referenced_tools"`) includes
`rollback_portfolio_import_bundle` for explicit confirmed bundle rollback, but omits the four compatibility-only
multi-session bundle creation, inspection, preview, and commit actions. Registry presence of
`list_manager_return_series` does not lift the manager-evaluation hold; setup does not invoke it.
The four held operational-diligence tools (roster funds, fund monitoring, fund review, and manager diligence
findings) are absent from `tools/list`. Stale direct calls return a typed non-retryable product-policy result;
`get_gradient_capabilities` retains `manager_diligence_product_hold` as the reason.
Pass the chosen `organization_id` from `list_organizations` to `list_portfolios`
and `get_gradient_capabilities`. If several organizations are returned and none
was chosen, ask before either call. The OAuth-bound context is a fallback for
calls without an explicit selector, not permission to pick an organization
silently. Surface the returned `organization` on portfolio lists and
`organization_context.selection_basis` on capabilities. Verify the returned
organization matches the chosen ID before using the response.
Run the dedicated `portfolio-import-governed` probe set only after the user
selects one source provider/account and one existing Gradient portfolio.
Use one session per selected data type. Holdings stage through
`stage_private_market_holding_records`; `commitment_master`,
`valuation_snapshot`, `cash_flow_event_ledger`,
`monthly_return_observation`, `benchmark_definition`, and
`benchmark_assignment`, plus `portfolio_master`, `allocation_node`,
`policy_configuration`, `public_security_position_snapshot`,
`fixed_income_analytics_snapshot`, `liquidity_terms`,
`classification_exposure_assignment`, `pacing_plan_entry`, and
`source_document_evidence` stage through `stage_portfolio_import_records`. The
probes are schema-driven: fetch the exact
schema for each selected type, preserve its identity and treatment, exhaust
source and run-history pagination, keep staging batches at or below the
returned limit and 100 records, present mappings before confirmation, report
every rejection and skipped item, and display the exact diff, all issues,
record/control reconciliations, `payload_digest`, and
`confirmation_receipt_id`.

Commitment create requires an explicit user-approved create-new decision and
an existing destination allocation selected from governed portfolio structure.
Never invent a commitment, fund, manager or allocation ID. Valuation and
cash-flow records require mapped existing commitments and preserve the exact
source value, unit, currency and sign convention without Claude calculations
or conversions. Preserve supersede predecessors and language, treat omissions
as no change, and keep reported metrics evidence-only.

Monthly returns accept exact finite source decimal strings with
`decimal_fraction` or `percentage_points`, require calendar month-end dates,
and write canonical `EntityReturn` observations only. Never write legacy
historical-returns JSONB, pre-scale the source value, reclassify a reported
net/gross/unspecified basis, calculate a missing return, or present a reported
value as Gradient-calculated. Reconcile the backend's schema-declared canonical
value to the exact source value and unit retained as immutable evidence;
reported evidence does not overwrite a Gradient-calculated metric.

Benchmark definitions map an existing organization-scoped benchmark or require
an explicit create-new decision; the server owns a created benchmark's ID and
slug. Commit and verify a definition before depending on it in a separate
assignment or benchmark-return session. Benchmark assignments target only
portfolio, allocation, commitment, or overlay subjects and only policy,
implementation, or passive roles. A role weight is allowed only for an
allocation and uses an exact decimal value from zero through one. The latest
effective-date record wins one subject/type/role key, older records are
skipped, and latest-date ties are blocking.

Phase 4 supports commit-enabled existing-portfolio master updates, allocation
map/create with explicit create-new and effective-tree validation, and
latest-effective-date policy merges. Phase 5 lanes are exact:
public-security "map_existing" commits while its create intent stops at preview;
fixed-income maps an existing holding only and never an overlay; liquidity maps
an existing commitment and merges scalar MALTS fields only; allocation and
commitment classification variants commit while "holding_factor" is
preview-only; pacing "map_existing" commits while its create intent is
preview-only; source-document evidence references an existing subject asset,
is permanently preview-only, and performs no document, blob, or subject-asset
write. Data-type availability never overrides a preview-only variant or intent.

The default safe probe path stops after preview plus read-only session/history
verification. Never call `commit_portfolio_import` during setup unless the user
explicitly confirms the exact displayed preview in the current conversation;
the selected treatment and publication readiness must both say commit-enabled,
the state must be `ready_to_commit`, and the exact receipt and digest must be
non-null. A preview-only treatment always stops after
preview. Provider recipes are optional; use only reviewed, current recipes and
fall back to field-by-field runtime-schema review when absent, unreviewed,
retired or drifted. Recipe status never grants commit eligibility.
Any provider, operation, data-type, schema identity/version, source-schema,
unit, pagination, mapping-profile, or dry-run drift invalidates the recipe.
Stop the current session on runtime schema drift; fallback supports preview,
not commit, until the runtime returns a current reviewed, commit-eligible
effective mapping profile. This connector workflow is not Gradient UI file
upload and must never claim first-party parser lineage or substitute UI
approval. Pass that exact receipt and digest, then verify through
`list_portfolio_import_runs`, `get_portfolio_import_session`, and governed
destination reads. The retired standalone run-rollback tool is not part of this
single-session workflow; do not substitute a bundle rollback for a single run.
Missing
source authorization is **Not ready**, not a reason to use an export or another
provider. Source writes and deletion by omission remain forbidden.

For client-owned Claude scheduled tasks, require
`approval_surface: "gradient_ui"`, stage and reconcile only, and return the
exact `start_portfolio_import_session.review_url`. Never resolve mappings,
preview, approve, commit, publish, or roll back in Claude. Every v1 scheduled
run requires Gradient UI review.

Menu status is canonical: Core workflows are runnable subject to their required tools; gradient-manager-evaluation is Blocked; operational-diligence workflows are Paused.

gradient-portfolio-review without `portfolio` can still review Gradient's illustrative portfolio: rate it **Partial**.
Apply the same Partial rating to gradient-portfolio-attribution and gradient-allocation-study when only the illustrative portfolio is
available; the report must carry the standard illustrative label and cannot describe a client portfolio.

For `gradient-allocation-study`, apply `mode_requirements` after the shared skill rating. Only
`private_markets` requires `get_private_markets_holdings`; if that tool is not advertised and available,
rate private-markets construction **Not ready** while leaving fixed income, global public equity,
marketable alternatives and real assets unchanged. A callable tool returning no mapped artifact is not a
connector failure: rate the mode Ready or Partial from its returned data coverage and use the typed
unavailable report block.
Rate the IC memo's Portfolio Analytics core, Allocation Strategy supplement, and Investment Due Diligence
supplement separately. If a relevant supplement is unavailable, rate the combined memo **Partial**, not
Not licensed. Do not withhold the other workspace's usable evidence. Report the reason per supplement:
**Not licensed (optional)** for confirmed lack of license and no evaluation access, **Evaluation (optional)**
for illustrative access, or **Unavailable (optional)** for other blockers. Mark an irrelevant supplement
not applicable.
Without `portfolio`, the memo can still be written from user-supplied holdings and CMAs; rate the core
**Partial** and say so.
