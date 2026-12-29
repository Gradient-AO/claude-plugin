# Changelog

## 7.0.0
- Setup now requires the connector's split licensing metadata. `strategyLab` identifies Investment Due Diligence only, and `allocationStrategy` identifies the independent Allocation Strategy license.
- Readiness and optional report diagnostics check the license and access mode for the selected workspace. Shared session and scenario helpers do not grant access to the other workspace. Tool names and existing product holds are unchanged.
- Client update: `/plugin marketplace update gradientcio`

## 6.18.1
- Added regression coverage for ODD and DDQ report validators, including evidence sourcing, layout, DDQ fund-split boundaries, and CLI errors. Validator behavior is unchanged.
- Client update: `/plugin marketplace update gradientcio`

## 6.18.0
- Added dedicated stock and ETF portfolio review and policy/rebalance skills, with branded PDF and PowerPoint delivery.
- Added menu and readiness checks for Public Market Portfolios and an opt-in, read-only canonical example probe. Default setup does not read client holdings or require the new views.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.10
- Fixed Risk Pulse to accept current and degraded GRIP readings while retaining compatibility with legacy `available` payloads.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.9
- Recommended Sonnet for Gradient workflows and documented where Claude Enterprise admins can set the default and disable Fable.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.8
- Recognize the connector's read-only Public Market Portfolio tools. They are optional and do not change Core setup checks.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.7
- Setup accepts `backend_analytics` and the deprecated `server` spelling in allocation recipes during the connector transition. Calculations run in the Gradient backend or analytics service.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.6
- Updated Strategy Lab skills and setup probes to use the connector’s preferred `get_strategy_lab_*` names. Existing `run_*`, `build_*`, and `analyze_*` names remain callable as deprecated aliases.
- Aligned the planned simulated and cross-lane attribution names with the connector’s `get_*` convention. Both remain planned, not callable.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.5
- Removed the unavailable saved Strategy Lab scenario comparison from the connector catalog. Listing and loading saved scenarios still works.
- PME reports accept server-side Strategy Lab session references. Setup probes explicitly request complete inline sessions for compatibility with older connectors.
- Removed the unsupported public-equity peer comparison from setup checks. Single-issuer fundamentals remain available as optional research.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.4
- Setup accepts connector epochs 4 and 5, and documents how to preserve exact decimal money values in reports.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.3
- Updated the setup GRIP index probe to use the connector's documented `lookback_days` argument.
- Passed the selected organization explicitly to the setup portfolio policy and ex-ante attribution probes.
- Aligned Risk Pulse's initial GRIP request and history pagination with the connector's advertised `lookback_days` and `history_cursor` arguments.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.2
- Withheld historical attribution effects when the attributed and stored entity returns differ by more than 25 bp, even when the benchmark reconciles.
- Required complete Signal Spotlight chart paths and suppressed standard-period figures when the underlying history does not cover the labeled period.
- Updated setup probes to find PME-ready illustrative commitments, run expected statistics by series ID, and anchor both attribution views to the latest available 12-month window.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.1
- Documented explicit portfolio-import consent and how to distinguish a missing grant from portfolio-access or runtime blockers.
- Improved setup handling for temporary tool discovery failures, ambiguous organizations, and default assumption sets.
- Clarified that operational diligence is paused by product policy and that named-manager evaluation is blocked separately.
- Client update: `/plugin marketplace update gradientcio`

## 6.17.0
- Added a read-only one-call-per-tool health manifest with explicit mutation, hold, availability, and fixture skips.
- Switched the workflow menu to compact capability discovery with backward-compatible summary fallback and structured reconnect blockers.
- Standardized manager evaluation and operational diligence as **On hold**, preserving internal reason codes and showing **No ETA announced**.
- Client update: `/plugin marketplace update gradientcio`

## 6.16.0
- Made workflow menu recommendations caller-aware: Core skills are shown only when their required connector tools pass scope, entitlement, availability, and product-hold gates.
- Hid scope-gated portfolio-import and product-held diligence tools from actionable discovery, clarified manager-evaluation product limitations, and documented verified-organization portfolio scoping.
- Updated setup for connector 0.12.0, including governed freshness, canonical metric bases, uniform pagination, opt-in Strategy Lab demo discovery, and pinned contract fixtures.
- Client update: `/plugin marketplace update gradientcio`

## 6.15.2
- Added reason codes to blocked manager evaluation and paused operational diligence. Clarified how authorized Strategy Lab series can be used without a saved-portfolio ID, and what to do when connector discovery is unavailable.
- Centralized GRIP interpretation and blocked Risk Pulse publication on failed saturation calibration. Added field discovery and projection examples and extended setup's epoch-4 read-only checks.
- Distinguished PME cash-flow readiness, builder and benchmark failures, and usable results without substituting demo evidence or reopening paused diligence.
- Client update: `/plugin marketplace update gradientcio`

## 6.15.1
- Marked `gradient-portfolio-import` as requiring the `portfolio:import` OAuth scope in generated catalog/menu views and updated preflight/contract checks to recognize both `availability_reason: oauth_scope_required` and `missing_oauth_scopes`.
- Removed the unshipped `show persistent attribution sources` trigger from `gradient-portfolio-attribution` and documented that `compare-lanes` runs in `fallback` until `compare_portfolio_attribution` ships.
- Added explicit `scope: "plugin_referenced_tools"` metadata to `shared/public-tools.json` and CI reconciliation against the 53-tool connector surface with explicit exclusions for unused bundle-lifecycle and held diligence tools.
- Prefixed paused ODD and blocked manager-evaluation descriptions so they are not routed for former trigger phrases, removed the stale `fit-plugin-release.json` stamp, moved maintainer documentation to the repository root README, and clarified setup readiness ratings and default probe counts.
- Client update: `/plugin marketplace update gradientcio`

## 6.15.0
- Hardened `gradient-setup` readiness checks and shared MCP evidence contracts to surface `validation.display_label` (`Note` for advisory checks, `Passed with notes` for `passed_with_warnings`), CMA `quality_receipt` status and governance flags, risk-free anchor provenance, and `organization_context` selection basis.
- Documented `firmFundDiligence` commercial entitlement vs product hold (`manager_diligence_product_hold`), opt-in `portfolio:import` OAuth scope guidance, and `detail: "full"` bounded `tools` requirements in setup and skill requirements.
- Client update: `/plugin marketplace update gradientcio`

## 6.14.3
- Separated capability checks from runtime probe verification in `gradient-setup`, adding runtime probes for Strategy Lab expected statistics (`build-then-run`), CMA regime compact delivery, CMA-implied ex ante attribution, and public-equity peer comparison.
- Enforced illustrative data-scope provenance assertions on Strategy Lab demo session probes and documented OAuth scope, PME exposure readiness, and illustrative vs live manager series boundaries in skill requirements.
- Client update: `/plugin marketplace update gradientcio`

## 6.14.2
- Added a `get_gradient_capabilities` OAuth scope preflight for `portfolio:import` in governed portfolio import before calling import tools.
- Extended setup readiness contract checks to assert `demo_set.manager_fund_series[0].get_return_series_query` alongside `series_id`.
- Client update: `/plugin marketplace update gradientcio`

## 6.14.1
- Updated public Gradient CIO links to the current website, Claude setup guide, platform overview, privacy policy, terms, and security pages.
- Client update: `/plugin marketplace update gradientcio`

## 6.14.0
- Expanded the public connector catalog and readiness contracts for Strategy Lab, research, macro, CMA, and public-equity workflows.
- Restored Risk Pulse as a Core workflow while retaining explicit saturation safeguards.
- Improved installed-copy validation, catalog generation, and connector contract checks.
- Client update: `/plugin marketplace update gradientcio`

## 6.13.0
- Modularized the shared PDF and PowerPoint renderers into reusable chart, primitive, post-processing, and layout components.
- Split renderer and report validation coverage into focused suites, removed obsolete fixtures, and strengthened packaging and source-hygiene checks.
- Consolidated release tooling around shared path, frontmatter, synchronization, validation, and command-resolution helpers.
- Client update: `/plugin marketplace update gradientcio`

## 6.12.0
- Enabled private-markets PME as a Core workflow backed by the live Strategy Lab PME builder.
- Added PME readiness contracts and probes, and tightened detailed capability requests to explicit bounded tool lists.
- Client update: `/plugin marketplace update gradientcio`

## 6.11.0
- Added Portfolio Lens support for server-returned inline allocation frontiers and governed regime batches, with explicit separation from loaded or saved portfolio analytics.
- Replaced the single Portfolio Lens cross-check recipe with spec-driven MCP evidence manifests and retained local calculations only as regression checks.
- Added setup probes for the new ad hoc allocation views and documented their non-overlap with Portfolio Lens presentation semantics.
- Client update: `/plugin marketplace update gradientcio`

## 6.10.2
- Aligned setup probes with MCP 0.11.1, including full CMA envelopes, economic risk basis, policy-target exposure, governed policy coverage, bounded historical-return calls, and optional PME diagnostics.
- Corrected portfolio-import readiness and public-tool guidance, while retaining rollback as the only client-catalog bundle lifecycle action.
- Fixed tactical-dashboard square layouts under Linux font metrics and made installed-copy packaging checks tolerate a missing marketplace manifest.
- Client update: `/plugin marketplace update gradientcio`

## 6.10.1
- Retired the Portfolio Construction alias and reorganized the generated menu around Start, portfolio reports, decisions, managers, and Quick Takes with explicit Blocked and Paused reasons.
- Removed remaining peer and retired-tool guidance, tightened public-tool reference validation, and packaged the expected-return source contract with the four portfolio decision workflows.
- Added the official Gradient logo to every Quick Take and refreshed Portfolio Lens regime mapping from the published regime-state contract.
- Client update: `/plugin marketplace update gradientcio`

## 6.10.0
- Added five Gradient Quick Takes: Portfolio Lens, Signal Spotlight, Risk Pulse, Tactical Dashboard, and Ask Gradient.
- Added synchronized canvas styling, bundled Inter fonts, standalone renderers, governed examples, and social copy guidance for square, portrait, and carousel delivery.
- Added Quick Take readiness requirements and connector probes for relative-return and GRIP data, plus catalog, packaging, and shared-kit validation.
- Client update: `/plugin marketplace update gradientcio`

## 6.9.0
- Added expected-return provenance and risk-free-rate source contracts across report workflows, including user-versus-CMA comparisons where both bases are available.
- Replaced Portfolio Construction with Allocation Study, added total-plan allocation and Liquidity & Pacing reports, and retained the former construction command as a one-release alias.
- Merged manager performance and portfolio-fit workflows into the blocked Manager Evaluation skill; removed shortlist, discovery, peer-ranking and held diligence dependencies.
- Paused operational-diligence workflows in the menu, added private-markets PME cash-flow readiness, and refreshed setup status reporting and probes.
- Centralized the report runtime, standards and public tool catalog at plugin level; added CI enforcement for references to unavailable tools.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.6
- Manager-diligence skills no longer call roster, monitoring, review, or findings tools. Readiness uses the capabilities hold reason `manager_diligence_product_hold`.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.5
- Removed manager peer/cohort percentile positioning from ODD reports, monitoring guidance, setup readiness, fixtures, and capability copy while preserving absolute named-manager Form ADV comparison.
- Prohibited peer and universe rankings in manager performance and manager-hire memos; shortlist advancement now uses user-specified benchmark-relative criteria and returned persistence evidence.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.4
- Removed the public peer-allocation intelligence tool and all related skill gating, workflow steps, readiness copy, fixtures and examples.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.3
- Aligned the public Gradient MCP catalog with the manager-diligence product hold while preserving structured hold responses for the four client-facing diligence reads.
- Removed held diligence tools that are not invokable from client discovery so skills no longer receive raw tool-not-found protocol errors.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.2
- Added the governed portfolio-import bundle lifecycle to the public Gradient MCP tool catalog.
- Retired the superseded standalone portfolio-import run rollback from public discovery.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.1
- Governed weekly equity-credit correlations with daily and monthly sensitivity and auditable proxy construction.
- Added composition-aware currency translation, dated factor currency weights, dual private-market risk bases, and desmoothed economic risk as the portfolio-statistics default.
- Expanded setup checks for policy-target exposure, persisted six-model identity, publishable policy weights, and illustrative holdings.
- Updated dense-matrix and supplied-weight analytics guidance for the remediated Gradient MCP contract.
- Client update: `/plugin marketplace update gradientcio`

## 6.8.0
- Added response-semantics v2 handling for field-level basis, uncertainty, lineage, validation, publication rights, attribution and required disclosures across Portfolio Analytics skills.
- Added explicit CMA currency composition and USD share, cash and return basis, private-market desmoothing comparisons, correlation estimation/confidence/anomaly evidence, regime-correlation application, regional regime reads and endorsed stresses.
- Added one-call bounded dense correlation matrices and Gradient-computed supplied-weight portfolio return, risk and Euler risk contribution; skills no longer recreate these analytics locally.
- Added policy-model identity and version dates, canonical sleeve-to-factor mappings and proxy flags, benchmark origin/derivation/validation metadata, and consistent screen total counts.
- Raised the minimum connector service contract to 0.11.0 and expanded setup probes for the new evidence and analytics paths.
- Client update: `/plugin marketplace update gradientcio`

## 6.7.0
- Added an explicit readiness catalog for Chronograph, PitchBook, Green Street, Octus, 9fin, MSCI, and Preqin, keeping every unobserved connector and lane access-unverified.
- Added independent per-provider-lane lifecycle evidence, persistence-mode and terms gates, synthetic golden references, and fail-closed schema-drift handling.
- Added deterministic synthetic provider-recipe goldens for commitments, cash flows, and valuations with runtime-schema, pagination, and fixture-safety checks.
- Added machine-readable readiness/recipe schemas, atomic provider-lane-data-type evidence, and lifecycle/path/identity validation.
- Added a fictional connector emulator plus a mapping-free onboarding skeleton generator for pre-connector acceptance testing.
- Preserved provider-neutral fallback discovery and Gradient review; candidate lanes never act as mappings or connector authorization.
- Client update: `/plugin marketplace update gradientcio`

## 6.6.1
- Made skill validator and memo-composer entrypoints load their bundled script dependencies in both repository and standalone-install execution, with a packaging guard that rejects plugin-root tool imports.
- Synchronized the internal GIPS report style with the shared renderer contract, replaced the stale generic writing guide with an explicit GIPS-only contract, and removed the unused GIPS chart-data copy.
- Added standalone skill packaging to CI and split the static release suite into focused contract modules with explicit imports while preserving every existing check.
- Client update: `/plugin marketplace update gradientcio`

## 6.6.0
- Expanded the provider-neutral `gradient-portfolio-import` workflow to the implemented Phase 4 portfolio master, allocation tree, and policy configuration treatments and the Phase 5 public-security, fixed-income analytics, liquidity, classification, pacing, and source-document-reference treatments.
- Documented exact Phase 5 publication lanes: public-security and pacing map-existing commits with create intents preview-only; fixed-income is existing-holding only with no overlay; liquidity is existing-commitment scalar MALTS only; allocation and commitment classifications commit while holding-factor stays preview-only; source documents are reference-only previews with no document writes.
- Preserved the explicit Gradient UI handoff: `approval_surface: "gradient_ui"` stages only and returns `start_portfolio_import_session.review_url`; mapping, preview, approval, publication, and rollback remain in Gradient.
- Added governed scheduled-task guidance: client-owned Claude schedules may stage and hand off but never auto-commit, and every v1 run requires Gradient UI review.
- Extended setup contracts, provider-recipe guidance, catalog copy, routing and import fixtures, and static release checks for all sixteen import types and their per-variant or per-intent gates.
- Client update: `/plugin marketplace update gradientcio`

## 6.5.0
- Added an explicit Gradient UI handoff mode: Claude stages connector data in an MCP session, returns the server-provided Portfolio Maintenance review link, and leaves mapping, preview, approval, publication, and rollback in Gradient.
- Client update: `/plugin marketplace update gradientcio`

## 6.4.0
- Expanded `gradient-portfolio-import` to the commit-enabled `monthly_return_observation`, `benchmark_definition`, and `benchmark_assignment` treatments exposed by the existing twelve-tool public workflow.
- Added exact source-value and unit controls for source-reported month-end returns, with backend-declared percentage-point canonicalization, `EntityReturn`-only publication, no legacy historical-returns JSONB writes, and no overwrite or relabeling of Gradient-calculated metrics.
- Added benchmark definition create/map dependencies and benchmark assignment controls for portfolio, allocation, commitment, and overlay targets; role-specific allocation weights, latest-effective-date selection, skipped older records, and blocking latest-date ties are preserved exactly.
- Extended public setup contracts, provider recipe guidance, catalog copy, completeness controls, commit verification, rollback, and schema/recipe drift behavior without adding or claiming any new connector tool.
- Separated Claude MCP read-only connector ingest from Gradient UI file upload and its first-party parser/UI approval path.
- Added a self-contained release descriptor to every skill so Claude reports the installed overall plugin release consistently, without mistaking individual skill contract versions for the marketplace release or relying on an unavailable plugin-root preflight script.
- Client update: `/plugin marketplace update gradientcio`

## 6.3.0
- Added the provider-neutral `gradient-portfolio-import` skill for governed private equity, real estate, infrastructure and private debt holdings workflows against existing Gradient portfolios and commitments.
- Added strict verbatim-value, declared-unit, exhaustive-pagination, bounded-batch, user-confirmed mapping, schema-drift and complete-rejection rules with no source writes or deletion by omission.
- Added preview-then-explicit-current-conversation commit using the exact displayed diff, issues, control and record reconciliations, payload digest and confirmation receipt, followed by run-history and portfolio-read verification.
- Added optional import history and fail-closed rollback guidance requiring a separate explicit request and the exact destination-after digest.
- Added a single-entry provider-recipe catalog, an explicit unreviewed Chronograph recipe, and fail-closed preview-only handling until a successful live connector dry run makes the exact mapping and schema eligible for review.
- Extended `gradient-portfolio-import` with provider-neutral `commitment_master`, `valuation_snapshot`, and `cash_flow_event_ledger` workflows using the generic schema-driven staging tool.
- Added explicit commitment-create allocation approval, existing-commitment requirements for valuations and cash flows, verbatim source value/sign preservation, evidence-only reported metrics, and versioned supersede language.
- Made provider recipes optional reviewed evidence with schema-drift invalidation; a provider-neutral Gradient mapping-profile approval artifact now joins runtime treatment and publication readiness in governing preview-only versus commit-enabled behavior.
- Expanded setup readiness and the public connector catalog to all twelve governed import tools and added generic Phase 2 staging contract coverage.
- Client update: `/plugin marketplace update gradientcio`

## 6.2.0
- Made every report cover a clean title page: eyebrow, title, subtitle, up to four identifying facts (for example Prepared for and Reviewed), confidentiality and brand. Status lines, signal boxes, coverage meters and system facts no longer appear on the cover.
- Replaced status jargon such as "Watch" and "Partial" with plain-language labels (for example "Near limit", "Partly available", "Passed with notes") across chips, tables, tiles and the PowerPoint output, and the executive conclusion is now a specific sentence.
- Removed the per-page data-scope banner and rebuilt the sources appendix with plain source names, unwrapped dates, a separate digest audit table and a one-sentence evidence coverage note.
- Fixed ordinal suffixes, currency formatting, duplicate empty states and setup table widths; the setup report now shows "Connection checks" and "Partly available".
- Rewrote sample key judgments to name their subject and state specific findings, and banned templated phrases.
- Added QA gates that fail a cover showing anything beyond its identifying metadata, more than four cover facts, raw chip objects, snake_case statuses outside the appendix, wrong ordinals and templated phrases, for both PDF and PowerPoint.
- Reports now show the connector's `display_label` beside each status when present, keeping raw values for the sources appendix. The construction Policy status tile uses that label instead of the raw status code, and the IC memo IPS status vocabulary is now Compliant, Near limit, Breach and Not assessed (replacing "Watch").
- Reports now print at their designed size instead of being shrunk to fit the page, and a new QA check fails any page whose content is wider than the page. Reports are 20–35% longer as a result; the attribution report target is now 8–12 pages (hard maximum 14), single-manager performance 6–10 pages (hard maximum 12) and the IC memo 13–20 pages (hard maximum unchanged at 22).
- Fixed stacked bars with negative values, wrapped long legends and removed duplicate axis ticks; range bars now handle negative lows, show a zero line and no longer repeat the range in their labels.
- Callouts and coverage notes no longer repeat their own title or status ("Not available — …" renders as a bold "Not available." lead), and completeness lines can name their unit (for example "roster subjects").
- Sources appendix: markdown source tables split into reader and audit tables, repeated tool names are removed, check labels stay on one line, a check detail that only restates the check is dropped, and audit columns with the same value in every row move into the table note. Long key parameters now wrap with the digest instead of producing tall narrow rows, and three-column lineage tables show full digests in the table instead of a separate note.
- Layout QA no longer flags the short page before an intentional page break or a heading that ends its own section at the foot of a page; a heading followed only by the footer is still flagged.
- Fixed the roster triage layout budget, which had copied the full ODD report's sections and failed every triage report.
- Replaced "peerIntelligence is not available" with "peer allocation intelligence is not licensed for this organization" and removed remaining "governed", "canonical" and raw error-code wording from sample reports.
- Client update: `/plugin marketplace update gradientcio`

## 6.1.2
- Fixed the roster triage layout budget, which listed single-manager ODD sections and blocked every triage report at pre-render QA; it now matches the documented executive, roster-detail and appendix sections.
- Restored the comprehensive portfolio review example, whose Liquidity and Commitments section declared a forced page break outside the layout budget and was rejected before rendering.
- Made example generation fail when any example is rejected before rendering instead of reporting it as a layout warning, and made it work when the output folder is on another filesystem.
- Regenerated the reference example PDFs and PowerPoints for the 6.1.x tile and legend changes, renamed the shortlist and operations-comparison examples to their consolidated skill modes, and added the triage example.
- Simplified maintainer checks: a pre-push hook and CI share `tools/quick_checks.py` (version, shared-file sync, catalog, Claude validation); CI no longer pixel-compares examples against committed references and instead requires every example to render. The sync check ignores Windows line-ending differences.
- PowerPoint decks are denser and shorter: a chart now shares its slide with its short lead-in and commentary, two consecutive simple charts in a section sit side by side, and text is sized to the slide width. The IC memo example drops from 49 to 34 slides, its hard ceiling.
- PDF reports no longer fail QA on a short closing page: the last page and the page before a required chapter break need only the orphan-tail fill, and a short final section under its heading is accepted.
- Layout repair now runs up to three passes and may lift an appendix's preferred page break; short tables whose wrapped text would exceed a page now paginate by row instead of being kept whole.
- Setup reports stack the Ready and Partial skill tables at full width instead of squeezing them side by side; the IC memo soft page target is 12–18; sample fixtures carry shorter data-scope cells and callouts. All 24 examples now pass layout QA.
- Client update: `/plugin marketplace update gradientcio`

## 6.1.1
- Made packaging acceptance run every registered public report validator from an isolated skill copy against its sample fixtures, proving that shipped local dependencies are sufficient.
- Made shared-copy parity a fail-fast release-gate check and a mandatory check immediately before every push.
- Improved report lines so long two-series names move to a legend without compressing the plot while x-band labels remain below the axis.
- Added compact single-row layouts for five- and six-tile report blocks while preserving readable narrow-line axes.
- Client update: `/plugin marketplace update gradientcio`

## 6.1.0
- Added connector-backed cumulative commitment cash-flow breakeven evidence with typed reached, not-reached and no-deficit states.
- Updated portfolio review, construction and IC memo guidance to preserve the governed breakeven period/value without recomputing truncated chart rows.
- Clarified that commitment pacing does not provide target-band Portfolio Drift and that Strategy Lab relative return is not saved-portfolio forward analytics.
- Raised the minimum connector version to 0.10.1 and expanded the setup contract probe for the breakeven metric.
- Client update: `/plugin marketplace update gradientcio`

## 6.0.0
- Updated the plugin for the breaking GradientCIO connector 0.10.0 contract (compatibility epoch 4) and its 65-tool public catalog.
- Removed the retired public `get_gradient_coverage`, `get_cross_domain_research`, `get_chart_data` and `get_market_positioning` tools.
- Moved chart-style portfolio evidence and 13F look-through into opt-in portfolio-exposure includes, preserving chart payloads, render hints and stable chart IDs.
- Routed scoped capability coverage, macro joins and positioning, 13F consistency and issuer risk, and monitor draft candidates through their canonical owner tools.
- Removed portfolio and allocation return-series usage in favor of governed portfolio historical returns.
- Client update: `/plugin marketplace update gradientcio`

## 5.8.1
- Made report validators and Inter fonts self-contained inside every packaged report skill, with isolated validation and rendering regressions.
- Updated portfolio attribution collection for allocation-scoped manager resolution, root-versus-drill-down benchmark bases, and requested-window drawdown labeling.
- Aligned attribution comparison example names with the consolidated skill and retained the 7–9 page target with an 11-page hard ceiling.

## 5.8.0
- Consolidated the public report catalog from 13 to 10 commands by moving attribution comparison, operational manager comparison and manager shortlisting into modes of their canonical skills.
- Moved roster triage from the full ODD workflow into manager monitoring while preserving focused full-report routing.
- Preserved existing report styling, renderers and mode-specific layout budgets, and strengthened mode, handoff and menu-order validation.

## 5.7.0
- Tightened the single-portfolio attribution contract around an 11-page hard ceiling, scoped visual unavailability, paired-dot expected returns, full-width return context, depth-1 cumulative selection and diagnostics-only residuals.
- Added safe direct-series imports for saved JSON tool responses and a plugin-version preflight that blocks only when a newer duplicate install exists.
- Redesigned shared PDF and PowerPoint covers with cleaner hierarchy, four-fact layouts, plain-language assessment labels and compact illustrative disclosures.
- Rewrote every shipped report example as a polished Investment Committee, investor or diligence deliverable using realistic illustrative subjects instead of test and renderer jargon.
- Kept setup as a distinct operational readiness report while moving connector versions, probes and contract-check detail off the cover.
- Added full public-sample disclosure to sources appendices, synchronized the internal GIPS renderer and added regression checks for cover copy, disclosure and cross-format parity.

## 5.6.0
- Expanded portfolio attribution into a validator-enforced 7–9 page report with cumulative linked effects, monthly segment heat, active-risk attribution, return context, depth-1 drill-down and aligned historical-versus-ex-ante comparison visuals.
- Aligned the attribution template, source appendix, reconciliation layout, manager-resolution workflow, field projections and allocation-tree limits with the live connector contract.
- Improved report heat maps, multi-series line labels, time-axis density, y-axis bounds and shared-page section mapping.
- Added `passed_with_warnings`, role-scoped judgment citations, explicit `not_applicable` guidance and mixed-scope handling to shared report validation.
- Corrected regime-state reasons, demo diligence links, user-selected regime labeling and projection metadata semantics in the GradientCIO server contract.

## 5.5.0
- Made private-markets PME collection fail fast on commitment cash-flow readiness, with canonical commitment resolution and a deterministic chat-only unavailable response.
- Added server-traceable J-curve, PME-path, multiples and since-inception IRR series, benchmark-window sensitivity evidence and per-view payload-digest lineage.
- Upgraded the PME golden to a validator-enforced 6–8 page report with contextual holdings separation and native editable PowerPoint charts.
- Expanded setup probes for the strict three-ID PME builder path, exposure readiness and the complete PME series contract.

## 5.4.0
- Upgraded the brief portfolio review to an IC-grade 6–8 page contract with benchmark-relative growth, excess, drawdown and rolling-risk evidence, liquidity and look-through visuals, governed forward fallbacks and explicit basis disclosures.
- Added mixed live/illustrative source validation, chip-aware Validation parsing, explicit `not_applicable` handling and canonical banner-only illustrative labeling.
- Improved report bands, time-series axes, executive signals, visual pagination and sources-table readability across all report skills.
- Aligned setup probes and portfolio-review guidance with benchmark calendar years, anchored dual growth series, rolling/drawdown payloads and dated macro spread series.

## 5.3.0
- Tightened attribution-comparison capability truthfulness and mode-specific page-layout contracts, including explicit planned-tool unavailable states.
- Standardized comparison charts and added native editable PowerPoint output for fallback and three-lane attribution examples.
- Fixed renderer table pagination and full source-digest wrapping.
- Standardized sources appendices as `Appendix — Sources and methods` with appendix number `A`.
- Added governed attribution period, Carino, active-weight and active-return lineage while keeping simulation and comparison capabilities planned.

## 5.2.0
- Completed Punch List 4 private-markets PME integration with commitment-scoped setup probes, separate primary and sensitivity sessions, and PME-native partial-evidence reporting.
- Added typed IDD handoff status propagation, a chat-only zero-evidence branch, source-mapping checks, and synchronized Workstream K contracts across report skills.

## 5.1.1
- Aligned manager-performance mode instructions, evidence-basis and source-table requirements with the strict IDD validator, including honest no-payload handling for failed Gradient calls and enforced recommendation-neutral language.
- Corrected lettered appendix rendering, intentional appendix-break whitespace QA and source-table pagination without report filler or hand edits.
- Updated Strategy Lab setup contracts for catalog benchmark parity, server-returned mapping rationale, separated realized and simulated relative metrics, and dated robustness windows.

## 5.1.0
- Tightened attribution comparison around canonical simulation capability naming, absent capability rows, benchmark-basis reconciliation, fallback sign tables, lane-basis tiles and authored forced breaks.
- Completed Punch List 2 report-layout integration: titled evidence keeps its opening rows, bounded evidence/Analysis pairs stay together, configured forced breaks are verified after rendering, and appendix pages now meet the same fill standard as body pages.
- Added bounded `data_scope_banner` provenance metadata to PDF and PowerPoint covers and running headers without replacing report identity, subtitle or confidentiality text.
- Expanded renderer and QA regressions for grouped evidence, sparse appendices, forced-break diagnostics and cross-format provenance rendering, alongside the Punch List 1 renderer/provenance fixes.

## 5.0.0
- Moved GIPS report review behind the ODD and investment-committee workflows as an internal firm/asset-owner evidence contract; removed its standalone command, menu group and top-level marketing.
- Added machine-checkable `data_basis`, canonical source classifications, Gradient tool-catalog checks, evidence digests and quantitative `[S#]` lineage to core report contracts.
- Replaced ambiguous shared IDD validator entrypoints with explicit per-skill commands while retaining strict centralized per-mode contracts and enforcing the full IDD–ODD–IC handoff schema.
- Corrected skill redirects and menu labels, and made peer-allocation context explicitly optional, capability-gated and non-blocking for portfolio construction.

## 4.0.0
- Removed the standalone macro-brief and equity-note research skills from the public plugin.
- Consolidated manager GIPS claim, verification and performance-integrity review into `gradient-odd-report`.
- Retained `gradient-gips-report-review` as the single GIPS skill, with firm and asset-owner modes and self-contained references and validation scripts.
- Removed the standalone GIPS standards briefing and policies gap-check skills, and updated catalogs, setup readiness, routing, examples and regressions for the reduced command set.

## 3.1.0
- Added governed ILPA portfolio-company look-through to private-markets Portfolio Construction through the new `get_private_markets_holdings` connector tool.
- Kept commitment exposure additive while treating company, sector, geography, valuation, leverage and covenant evidence as a non-additive diversification overlay.
- Preserved canonical holdings, exact ILPA source values and projected ranges as distinct lanes with artifact, parser, draft and projection lineage.
- Added private-markets-only setup readiness, fictional connector probes, structured report evidence, strict validator regressions and refreshed PDF/PowerPoint examples.

## 3.0.0
- Consolidated the public catalog from 27 commands to 21, with mode-driven manager-performance, portfolio-construction and GIPS report-review skills.
- Added capability-gated portfolio attribution comparison with governed historical, ex ante and simulated lanes; absent server capabilities remain typed unavailable without local derived analytics.
- Added strict per-skill and per-mode validator registration, golden fixtures, negative contract mutations, expanded routing coverage and Claude-backed release routing evaluation.
- Removed the retired Strategy Lab diversification tool from public requirements and setup probes; unsupported diversification evidence now uses typed unavailability.
- Fixed PDF coverage-status wrapping and final-source-row orphaning, with focused renderer regressions.

### Command migration from 2.8.1

| 2.8.1 command | 3.0.0 command or mode |
|---|---|
| `gradient-macro-brief` | `gradient-research-macro-brief` |
| `gradient-equity-note` | `gradient-research-equity-note` |
| `gradient-idd-manager-compare` | `gradient-idd-manager-performance` with `meta.mode: compare` |
| `gradient-idd-manager-track-record` | `gradient-idd-manager-performance` with `meta.mode: single` |
| `gradient-idd-manager-robustness` | `gradient-idd-manager-performance` with `meta.mode: robustness` |
| `gradient-manager-compare` | `gradient-odd-manager-compare` |
| `gradient-ddq-reconcile` | `gradient-odd-ddq-reconcile` |
| `gradient-manager-monitor` | `gradient-odd-manager-monitor` |
| `gradient-portfolio-attribution-report` | `gradient-portfolio-attribution` |
| — | `gradient-portfolio-attribution-compare` with `meta.mode: fallback` or `three_lane` |
| `gradient-private-markets-portfolio-construction` | `gradient-portfolio-construction` with `meta.mode: private_markets` |
| `gradient-fixed-income-portfolio-construction` | `gradient-portfolio-construction` with `meta.mode: fixed_income` |
| `gradient-global-public-equity-portfolio-construction` | `gradient-portfolio-construction` with `meta.mode: global_public_equity` |
| `gradient-gips-manager-diligence` | Unchanged |
| `gradient-gips-policies-gap-check` | Unchanged |
| `gradient-marketable-alternatives-portfolio-construction` | `gradient-portfolio-construction` with `meta.mode: marketable_alternatives` |
| `gradient-real-assets-portfolio-construction` | `gradient-portfolio-construction` with `meta.mode: real_assets` |
| `gradient-gips-asset-owner-review` | `gradient-gips-report-review` with `meta.mode: asset-owner` |
| `gradient-gips-report-review` | `gradient-gips-report-review` with `meta.mode: firm` |
| `gradient-gips-standards` | Unchanged |
| `gradient-idd-manager-portfolio-fit` | Unchanged |
| `gradient-idd-manager-shortlist` | Unchanged |
| `gradient-idd-private-markets-pme` | Unchanged |
| `gradient-ic-memo` | `gradient-decision-ic-memo` |
| `gradient-menu` | Unchanged |
| `gradient-odd-report` | Unchanged |
| `gradient-portfolio-review` | Unchanged |
| `gradient-setup` | Unchanged |

## 2.8.2
- Refreshed the 20 reference example PDFs and PowerPoints to the current report theme and layouts; they had not been regenerated since the 2.7.0 renderer changes.
- Reference examples are now generated through the production layout QA with each skill's layout budget, so they include the same page-break repair users receive.
- Fixed example generation failing with `ModuleNotFoundError: report_theme`, which had blocked the golden example and visual regression CI step.
- Example page-fill gaps are now reported as CI warnings; the visual comparison against committed examples stays strict.

## 2.8.1
- Separated return-based investment diligence from Form ADV operational diligence across skill descriptions, menu summaries and handoffs; `gradient-manager-compare` is now described as the operational comparison and Form ADV screen, and `gradient-idd-manager-shortlist` as the return-based shortlist. Public command IDs are unchanged.
- Split Manager Hire and candidate-selection handoffs in the ODD report, IC memo and five construction skills into return/benchmark evidence (`gradient-idd-*`) and operational evidence (`gradient-manager-compare`, `gradient-odd-report`).
- Documented inbound IDD handoffs in the ODD report and IC memo, and aligned ODD report and robustness handoff metadata with their workflow steps.
- Clarified that `gradient-idd-manager-portfolio-fit` covers one manager's add-or-replace effect while the construction skills design the whole sleeve or program.
- Restored arrows and dashes that were garbled in the six IDD skill files.
- Added routing fixtures for ADV versus return-based shortlists, operational versus performance comparison, manager fit versus sleeve construction, and IC memo manager-hire handoffs.

## 2.8.0
- Added six Strategy Lab investment-due-diligence skills for manager comparison, track-record assessment, robustness, portfolio fit, private-markets PME and shortlist construction.
- Reorganized the generated catalog around Research, IDD, ODD, Portfolio, Compliance, Decision and Admin metadata while preserving existing public command IDs.
- Enforced the versioned shared report theme, layout and PDF/PowerPoint renderers across every report skill.
- Added centralized IDD/ODD methodology contracts, a validated IDD-to-ODD-to-IC handoff envelope and common IDD report validation.
- Added per-manager benchmark mappings, bounded rolling evidence, public diversification/correlation analysis, canonical return-series subject links and explicit factor/peer availability coverage.
- Expanded setup readiness with the public diversification tool and its full contract probe.

## 2.7.0
- Centralized PDF and PowerPoint colors, typography, dimensions, branding and template validation in one versioned report theme.
- Added an immutable shared layout policy for metadata, chart-table appendices, page-break semantics and versioned cross-format budgets.
- Replaced hard report page ranges with section content budgets, soft page targets and hard safety ceilings.
- Added one-command PDF and PowerPoint QA with structured body-only diagnostics, concrete repair levers and output-specific contact sheets.
- Moved long returned chart tables to generated data appendices while keeping representative body previews and source-truncation disclosures.
- Fixed compact currency axes, crowded line-series labels, short-tail orphans and sparse preferred page breaks in the shared renderers.
- Reworked analytical report structures around decision-first narratives, governed lead visuals and explicit Claude analysis slots, with profile-aware design lint preventing sparse hard breaks and table-first analytical sections.
- Added per-section worked analysis examples and non-blocking quality notes that flag thin, boilerplate or non-specific callouts without changing report validation results.
- Added concise skill-menu summaries and routed macro briefings under Review.
- Aligned equity filing-period probes and portfolio attribution guidance with governed benchmark and excess-return bases.

## 2.6.0
- Added a lightweight grouped skill menu and generated README catalog while preserving existing public command names.
- Shortened routing descriptions, clarified the five asset-class construction routes, and moved heavy workflow detail into step-specific references.
- Added actionable unavailable outcomes and validator repair messages, plus enforced report page-budget checks before delivery.
- Removed resolved connector issue registries and workaround references from shared and skill-specific guidance.
- Documented chart row limits, targeted chart IDs and truncation handling for portfolio reports.
- Added categorical-line, signed-bar and 40-row table renderer regressions, plus explicit unavailable states for unresolved manager subjects.
- Added governed fund diligence monitoring/review reads to setup verification, manager monitoring, and ODD guidance, including exclusive firm-or-fund review logging safety.

## 2.5.3
- Required the IC memo factor-and-currency visual by its exact connector chart ID while preserving the returned chart title and payload.
- Hardened shared PDF chart rendering for category/date/numeric line axes, signed-bar label gutters, and deterministic 12-row mixed-unit table fallbacks.
- Clarified trailing-12M, attribution-basis, and synthetic manager-evidence guidance and replaced obsolete known-issues-table references with supported contract-boundary guidance.

## 2.5.2
- Removed superseded connector workarounds from shared portfolio guidance, DDQ reconciliation, and setup contract checks.
- Kept the supported connector-boundary registry while removing the stale known-issues section.

## 2.5.1
- Aligned setup probes and portfolio guidance with the current connector contracts for full historical-return coverage, fixed-income aggregates, three-series Strategy Lab comparisons, DDQ filing-date assumptions and preview-only write surfaces.
- Added connector `pie` chart-hint rendering to the shared report renderer while preserving table fallback for mixed-unit data.
- Centralized shared report-validation policy and split the regression harness into focused suites without dropping PDF, PowerPoint, layout or release-quality gates.
- Moved cheap version and shared-file parity checks ahead of renderer installation in CI.

## 2.5.0
- Added licensed Inter assets and upgraded the shared PDF renderer for flowing sections, split tables, heading keeps, signed/narrow bars, table-width controls, and waterfall, band, stacked, heat and timeline blocks (P0-1, P0-2, P0-3, P0-4, P0-5, P0-6, P0-7, P0-8).
- Added deterministic layout checks for sparse pages and orphan headings (P0-9).
- Standardized four executive tiles, visual minimums, sourced four-part analysis, page-two key judgments, message-first kickers, cross-source context, markdown/visual composition, polish validators and fictional golden examples (P1-1, P1-2, P1-3, P1-4, P1-5, P1-6, P1-7, P1-8, P1-9).
- Applied the complete per-skill visual, analysis, context and flow upgrade across IC memo, construction, portfolio review and attribution, ODD, equity note, manager compare and monitor, DDQ, GIPS, macro brief and setup (P2).
- Added native editable 16:9 PowerPoint output alongside PDF from one validated `report.json`, with overflow, empty-placeholder, chart-data, conversion and visual-regression quality gates.
- Added validated pie and doughnut charts with up to eight slices in PDF, PowerPoint and connector chart-hint rendering.

## 2.4.1
- Expanded setup contracts with complete 100-row sample-portfolio returns and dry-run monitoring, review and Strategy Lab scenario probes.
- Replaced stale setup exceptions with the active P-23 DDQ-date and P-25 exposure-metric workarounds.
- Aligned portfolio skills on projected historical-return coverage, partial-year and unfunded disclosures, and governed fixed-income aggregates.
- Required fund-scope DDQ extraction for service-provider labels and explicit as-of dates on transcribed claims.

## 2.4.0
- Added a validated visual and sourced Claude-analysis layer for IC memos, including required executive tiles, portfolio charts, semantic visual slots and fail-closed JSON composition.
- Added deterministic JSON validators and analysis boundaries for brief portfolio reviews, ODD reports, DDQ reconciliations, equity notes, manager comparisons and manager-monitoring digests.
- Brought all five portfolio-construction packs, portfolio attribution and comprehensive portfolio reviews onto the same four-tile, visual-slot and sourced four-part analysis contract, with shared construction validation and fail-closed delivery gates.
- Added shared GIPS visual composition and validation for asset-owner, manager-diligence, policies-gap and report-review workflows while preserving their paste-ready markdown handoffs.
- Expanded fictional render and negative-contract fixtures for missing visuals, invalid source tags, signed values, prohibited recommendations, all four GIPS handoff variants and failed-composition output safety.

## 2.3.4
- Required coherent capability-level access modes in connector validation and readiness guidance.
- Strengthened exposure probes for aggregate scope and status, fixed-income reconciliation and typed null reasons.
- Distinguished compact `not_applicable` and `not_run` validation outcomes without treating omitted checks as passed.
- Aligned canonical CMA allocation checks and fund-scope DDQ aliases with their current contracts.
- Preserved typed GRIP degradation and outlook reasons plus The Read visual-unavailability reasons.

## 2.3.3
- Corrected the sample fixed-income exposure probe to use the required lowercase filter and actual `portfolio_totals` response path.
- Required exact lowercase exposure-classification inputs across shared and portfolio-review guidance.
- Updated the connector cutover gate and capability guidance for compatibility epoch 3, including effective capabilities, product entitlements and per-tool access modes.
- Added governed exposure-scope, fixed-income aggregate, null-reason, CMA allocation and fund DDQ alias probes; removed the obsolete P-15 client-side weighting workaround.
- Added structured The Read visual-unavailability guidance for missing macro history and retained GRIP degradation reasons.

## 2.3.2
- Replaced stale setup known issues with the active P-01 commitment-pagination and P-15 fixed-income aggregation limits.
- Strengthened required setup coverage for the illustrative portfolio, session-bound IDD Strategy Lab tools, and dry-run finding, watchlist, roster and upload writes.
- Required historical-return reports to project response fields and disclose unfunded commitments, partial 2016 / 2026 years and bounded commitment detail.
- Documented canonical exposure display names plus case-insensitive snake_case aliases and added the temporary NAV-weighted fixed-income aggregation rule.
- Aligned chart guidance and setup probes with P-07: `get_chart_data` now exposes only allocations and commitments, while session-bound Strategy Lab expected-statistics remains supported.
- Expanded regression checks for removed tool, domain and chart references while retaining Strategy Lab simulation, saved scenarios and expected-statistics.

## 2.3.1
- Required portfolio reviews to gate peer-allocation calls from capabilities and show a reader-visible skip explanation when Peer Intelligence is not licensed.
- Added comprehensive-template, fixture and validator coverage for the optional peer-entitlement path.

## 2.3.0
- Kept historical-return evidence inline-readable with section field projections, split detail calls and paged commitment benchmark rows.
- Required every historical-return skill to disclose `partial` coverage and `no_subject_returns` instead of substituting another series.
- Expanded setup coverage for sample-portfolio analytics, dry-run diligence writes and session-bound Strategy Lab IDD tools.
- Replaced the stale setup known-issues history with the currently reproducible issue set and removed retired tool references.
- Mapped fixed-income duration, spread duration and yield to maturity to the connector's real exposure fields while keeping unsupported yield-to-worst and OAS explicit.
- Made peer allocation optional in portfolio reviews so missing `peerIntelligence` entitlement is reported without failing the review.

## 2.2.1
- Fixed the equity risk-findings readiness probe so a valid empty findings result no longer degrades the equity-note skill.
- Clarified that equity notes report the connector's reason when no risk findings were extracted.

## 2.2.0
- Added a portfolio-attribution report skill for any saved portfolio, with a fixed 10–14 page historical and governed ex ante Brinson-Fachler analysis.
- Added the governed `get_portfolio_ex_ante_attribution` connector contract to setup readiness and full self-test coverage.
- Added deterministic attribution validation, typed-unavailable and illustrative-label checks, and a fictional 12-page render regression.
- Kept realized and expected attribution bases explicit and prohibited local effect calculations or unsupported attribution substitutes.

## 2.1.0
- Added private-markets, fixed-income, global public-equity, marketable-alternatives (hedge-fund) and broad real-assets portfolio-construction skills.
- Added standalone 10–14 page IC decision-pack templates with asset-class charts, recommendations, implementation steps, risks and approvals.
- Added deterministic validators, fictional render fixtures and regression coverage for all five reports.
- Expanded setup readiness and contract probes to cover allocations, expected-statistics and commitments chart packs used by construction reports.

## 2.0.0
- Updated the connector contract for Gradient MCP 0.9.0 and compatibility epoch 2.
- Removed four retired Strategy Lab tools and the synthetic-indicators macro-signals view from public skill requirements.
- Simplified selected-series Strategy Lab calls so the connector builds sessions from return-series IDs.
- Clarified blocking versus advisory validation and compact capability semantics.

## 1.6.3
- Clarified compact capability, validation and portfolio-exposure semantics.
- Added guidance for deterministic DDQ aliases and the complete fund checklist.
- Documented explicitly illustrative synthetic 13F evidence for canonical demo managers.
- Refreshed setup checks for current The Read, regime-state, event, entity-fact and CMA-consensus contracts.
- Added server-built sample sessions for Strategy Lab compute probes and a non-persistent DDQ upload preview.
- Updated the canonical example portfolio attribution probe for available linked Brinson-Fachler evidence.
- Clarified that `portfolio_id` remains a compatibility-only Strategy Lab builder field and that the public package intentionally leaves client branding unset.

## 1.6.2
- Removed angle-bracket placeholders from the equity-note skill description so claude.ai shows it in full.
- Removed `privacyPolicyUrl` from `plugin.json`; claude.ai ignores it and the privacy policy stays linked from the README.

## 1.6.1
- Added a shared module-scope contract separating Portfolio Analytics portfolio IDs from Strategy Lab return-series sessions and demo data.
- Expanded setup probes across Portfolio Analytics and the Strategy Lab demo catalog, return series, session builder and compute path.
- Split IC memo readiness by module, made Strategy Lab optional with Partial status, and documented governed attribution and policy tools plus the local Brinson fallback.
- Standardized illustrative labeling, refreshed known issues, kept `asOfDate` optional, and restricted credit-spread calls while MD-1 remains open.

## 1.6.0
- Added a selectable comprehensive portfolio-review mode that targets 15–20 pages while retaining the existing 5–8 page brief.
- Added deterministic sections for historical returns and Brinson attribution, allocation and policy, exposures and concentration, realized risk, projected return and risk decomposition, liquidity, evidence coverage, and sourced analysis and considerations.
- Kept portfolio reviews non-prescriptive: Claude identifies observations, implications, uncertainty and discussion considerations, while decisions remain in the IC memo workflow.
- Added a comprehensive review template, writing standards, JSON validator and fictional 15-page render fixture with page-count and content regression checks.
- Clarified the boundary between saved-portfolio analytics and optional Strategy Lab selected-series simulations; forward decomposition is never mislabeled as attribution.
- Bound IC memo examples and setup probes to saved MCP evidence states, risk-observation methods, and typed attribution unavailability.

## 1.5.0
- Moved portfolio policy, realized attribution, historical performance, exposure rollups, equity leverage and DDQ numeric gaps to versioned Gradient MCP evidence contracts.
- Removed local report-calculation scripts and fallbacks; reports now cite server-returned values, methodology identities, coverage and typed unavailable reasons.
- Added minimum connector readiness checks for service version 0.8.0, compatibility epoch 1 and the required tool/field/probe surface.
- Expanded manager-diligence evidence probing, fixed batch DDQ and regional-research contract coverage, and classified remaining connector limitations with owned review tickets.
- Slimmed connector discovery metadata while preserving runtime validation and a measured 20%-below-protocol response budget.

## 1.4.4
- Separated Portfolio Analytics saved-portfolio evidence from Strategy Lab return-series analysis across the IC memo, portfolio review and setup guidance.
- Re-mapped IC memo sections and its worked example to Portfolio Analytics sources; Strategy Lab is now an optional, separately reported supplement.
- Added independent Portfolio Analytics and Strategy Lab contract probes, standardized illustrative labels, clarified The Read's historical cutoff, and removed optional selectors from credit-spread calls.
- The setup contract check now requires complete coverage of all 10 governed credit-spread input series and an explicit regime-state status; unavailable regimes are treated as valid evidence gaps when accompanied by `unavailable_reason`.
- Re-synced the bundled shared skill files for the 2026-10-05 MCP contract refresh.

## 1.4.3
- Removed resolved `get_the_read` failures from the known-issues table and made the latest-publication contract explicit.
- Clarified that macro briefs do not require `asOfDate` unless the user requests a historical edition.
- Added explicit contract coverage for the canonical sample portfolio and batched dry-run diligence previews.

## 1.4.2
- Setup checks now distinguish effective MCP capabilities from commercial entitlements.
- The roster add preview verifies that an optional rationale is accepted.
- The 13F overlap probe uses two verified, holdings-ready catalog firms.
- Removed resolved event-publication and 13F-identity workarounds from the known-issues table.

## 1.4.1
- The setup contract probe now reads the latest published brief instead of passing the failing historical `asOfDate` option.
- Macro briefs now treat `asOfDate` as optional and record the publication date resolved by the connector.
- IC memo consensus checks use inline portfolio allocations for illustrative portfolios and reserve `portfolio_id` for stored licensed portfolios.
- IC memo and portfolio-review guidance no longer mislabels Strategy Lab relative-return metrics as Brinson attribution.
- Strategy Lab guidance excludes unsupported `envelope` and `fields` parameters, and chart-data guidance carries the selected organization when offered.

## 1.4.0
- Added governed dashboard chart-data discovery and report guidance for portfolio reviews and IC memos.
- Added one generic `chart` report block that renders returned line, bar, or table hints without chart-specific mappings, scales percentage axes correctly, and falls back to a table for mixed units.
- Expanded setup checks to validate the chart catalog, portfolio availability, and one chart pack.

## 1.3.1
- The setup self-test now verifies that `extract_ddq_claims` returns a stored document ID before reusing that document for persisted reconciliation.
- The roster write preview now exercises add with a canonical fund ID instead of relying on firm-level enrollment behavior.
- Connector probes are checked against a generated public-tool catalog, with dependency validation centralized in the runtime contract checker.
- Static release checks now validate the generated catalog on every checker path and reject unknown tool names in skill requirements.

## 1.3.0
- Expanded the setup self-test to cover illustrative portfolio reads, Strategy Lab, roster events, organization-scoped manager discovery, compact capability discovery, dry-run write previews and persisted DDQ save previews.
- Contract checks now support non-null and exact-value assertions plus dependency-based argument chaining between probes.
- Removed resolved MCP workarounds and clarified illustrative evaluation access.
- Made GradientCIO the explicit default report brand while preserving optional client branding.

## 1.2.3
- The PDF renderer makes no network requests: the Inter font (OFL-1.1) now ships in `assets/fonts/` and is embedded in each report, instead of being downloaded from Google Fonts. Reports look the same and render offline.
- Test fixtures: removed a leftover real assets-under-management figure.

## 1.2.2
- Privacy policy link added (`privacyPolicyUrl`: https://www.gradientcio.com/home/privacy) and linked from the README.

## 1.2.1
- Licensed under Apache-2.0 (LICENSE and NOTICE at the repository root; `license` set in plugin.json).
- Plugin icon added (`.claude-plugin/icon.png`).
- The PDF renderer no longer reads any environment variable; pass a branding file with `--brand` or use `branding.json` at the plugin root.

## 1.2.0
- New skill **gradient-portfolio-review**: quarterly or annual total-portfolio review (returns vs benchmark, calendar years, risk, allocation vs policy ranges, exposure, 13F look-through). Works on Gradient's illustrative portfolio without Portfolio Analytics.
- New skill **gradient-manager-compare**: screen advisers or compare 2–5 managers side by side (Form ADV, service providers, operational flags, 13F overlap) with next steps.
- New skill **gradient-equity-note**: sourced research note on one US-listed issuer (fundamentals and changes since the last filing, peers, risk factors, earnings release, hedge-fund crowding, roster holders). Not investment advice.
- Follow-up actions: the monitoring digest and ODD report can log a review, update a finding and start ADV monitoring; the IC memo can save its scenario to Strategy Lab. Every write is previewed first and needs your confirmation; scheduled runs never write.
- ODD report adds the ADV-to-13F consistency check. Macro brief adds a positioning slide (CFTC futures, hedge-fund crowding) and optional regional data. IC memo uses realized portfolio returns, the policy allocation tree and 13F look-through.
- Fix: the IC memo no longer calls the failing GRIP index view; it reads GRIP from the Gradient signal.
- gradient-setup checks 11 more data contracts and lists the new skills; known issues updated.

## 1.1.1
- Fix: PDF rendering and helper scripts now read and write files as UTF-8, so reports render on Windows (previously could fail with a "charmap" error).
- README: how to turn on automatic updates (Claude Code), and org-wide setup for Team/Enterprise admins.
- Maintenance: CI actions updated and runner pinned; maintainer notes consolidated in CLAUDE.md.

## 1.1.0
- First public release: setup check, ODD report, DDQ reconciliation, manager monitor, macro brief, IC memo and five GIPS skills, with the bundled GradientCIO connector.
