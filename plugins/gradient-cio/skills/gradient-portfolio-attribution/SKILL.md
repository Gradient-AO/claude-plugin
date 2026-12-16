---
name: gradient-portfolio-attribution
description: "Create single-lane or multi-lane portfolio attribution reports for one saved portfolio. Triggers: 'prepare an attribution report', 'run Brinson analysis', 'show sources of active return', 'compare historical and ex ante attribution'."
metadata:
  version: "6.0.0"
  style_contract: "2.3.0"
  group: "Portfolio reports"
  subject: "portfolio attribution"
  output: "report"
  menu_order: "20"
  modules: "portfolio"
  contracts: "portfolio-attribution"
  handoffs: "gradient-portfolio-review,gradient-decision-ic-memo,gradient-allocation-study"
  modes: "single,compare-lanes"
  status: "core"
  summary: "Explain portfolio attribution or compare compatible historical and ex ante lanes."
---

# Portfolio Attribution

Before using any expected return, excess return, or Sharpe ratio, read `references/contracts/expected-return-sources.md` and apply its return-source, weight-basis, comparison, and risk-free-rate labels.


Produce a sourced attribution report for one saved portfolio in exactly one
public mode:

| Mode | Use when | Mode contract |
|---|---|---|
| `single` | Explain historical and governed ex ante sources of return in a focused report | `references/modes/single.md` |
| `compare-lanes` | Compare compatible historical, ex ante and capability-gated simulated attribution lanes | `references/modes/compare-lanes.md` |

`compare-lanes` always runs in `fallback` until the server exposes the planned cross-lane comparison and simulation tools; do not claim persistent attribution sources from fallback results.

Do not combine public modes in one report. Read
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/portfolio-attribution.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/contracts/mcp-evidence-and-analytics.md`,
`${CLAUDE_PLUGIN_ROOT}/shared/module-scope.md`, and the selected mode contract before
collection. Apply the evidence contract to every Portfolio Analytics response,
including field-level basis, uncertainty, lineage, validation, publishing
rights, disclosures, portfolio identity, factor mappings, and benchmark
origin.

For return context in either mode, run the shared Historical standard periods
projection before using `standard_periods`. Use figures only from rows with
`coverage_status: available`; preserve each other period and its missing reason.

## Shared rules

- Historical attribution comes only from `get_portfolio_attribution`; governed
  ex ante attribution is labeled **user ER × current actual weights** and comes
  only from `get_portfolio_ex_ante_attribution`.
- Add a visible benchmark-composite versus benchmark-entity reconciliation
  note whenever the returned benchmark-side gap exceeds 25 bp.
- Before drafting either mode, run the **Portfolio return reconciliation gate**
  from the shared attribution contract on each historical response. A blocking
  portfolio-side gap withholds the attribution headline, effects and comparisons.
- Keep CMA-implied ex-ante attribution unavailable until the connector exposes
  explicit `return_source`; never derive it locally.
- Strategy Lab, expected-statistics charts, local Brinson calculations, and
  return points never substitute for governed attribution.
- Preserve returned methods, units, dates, bases, effects, residuals,
  diagnostics, coverage, availability reasons, request IDs, and source
  digests. Missing evidence is typed unavailable, never zero.
- Historical, expected, and simulated lanes remain distinct. Expected values
  are assumptions, not forecasts.
- In `single` mode, deliver 8–12 PDF pages with a hard ceiling of 14. If
  held-manager resolution fails, use exactly `Manager findings: Not assessed —
  <error_code>; request ID <request_id>.` Label broader diligence exactly
  `Organization-wide context — not verified as held`.
- This skill reads only and never recommends a trade, rebalance, manager
  action, allocation, or vote.

Read `references/plugin-release.json` for the installed overall release. If
asked about versions, report its `release_version`; do not infer the release
from this skill's `metadata.version`.

## Handoffs

Broad portfolio monitoring → `gradient-portfolio-review`; a proposed trade,
rebalance, allocation change, or vote → `gradient-decision-ic-memo`;
asset-class construction → the relevant mode of
`gradient-allocation-study`.
