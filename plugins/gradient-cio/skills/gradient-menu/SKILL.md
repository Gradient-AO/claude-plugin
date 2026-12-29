---
name: gradient-menu
description: "Browse GradientCIO workflows or check the installed plugin release. Triggers: 'show the skill menu', 'list GradientCIO commands', 'help me choose a workflow', 'check the GradientCIO plugin version', 'is the GradientCIO plugin up to date'. For connection readiness use gradient-setup."
metadata:
  group: "Start"
  subject: "skills"
  output: "menu"
  menu_order: "10"
  modules: "none"
  contracts: "none"
  handoffs: "gradient-setup"
  version: "0.1.1"
  delivery: chat
  status: "core"
  summary: "Browse GradientCIO skills and choose the right command."
---

# GradientCIO Skill Menu

Reply in chat only. Do not generate a readiness report or render a PDF.

For a workflow or skill listing, call `get_gradient_capabilities` with
`detail: "compact"` before presenting commands. Use `available_tools` as the
callable set and `blockers` as the reason a required tool is unavailable. If
the connector rejects compact detail, retry once with `detail: "summary"` for
backward compatibility. If a compact blocker or summary row is ambiguous,
request `detail: "full"` with an explicit `tools` array, in batches
of at most 10 required tool names. Treat the returned tool rows as the final
invocation gate: include a Core workflow only when every required tool in
`references/skill-requirements.md` is present with
available and has no product hold. For summary/full responses, also require
`available: true` and `scoped: true`. Apply the workflow's
`metadata.oauth_scopes` gate as well. Never present Blocked or Paused workflows
as actionable commands. If capability discovery fails, explain that live availability could not be verified.
Show only `gradient-menu` and `gradient-setup`; do not infer availability from
this static catalog.

The generated catalog below is the installed workflow inventory, not evidence
that every command is usable by the current caller. Filter it before replying.
For Public Market Portfolios, verify `publicMarketPortfolios` and check the installed
schemas for the required views; compact tool names alone do not prove view support.
Use summary capabilities in the confirmed organization if compact detail does not
give the access basis. Show illustrative-only workflows as **Illustrative evaluation**
and don't imply they can read a client portfolio. Use the stock/ETF review command
for monitoring and the policy/rebalance command for policy, models and scenarios;
keep Multi-Asset reviews in Portfolio reports.

For private-markets PME, confirm usable `portfolio` and `strategyLab` (Investment Due Diligence)
in the selected organization's summary before recommending the workflow. `allocationStrategy` is
independent and does not unlock PME, even when the shared session builder is callable. The optional
Allocation Strategy diagnostics in allocation studies, portfolio reviews and IC memos do not gate
those skills' saved-portfolio core. Manager evaluation and operational diligence remain on hold.

For a plugin version or update-status request, read
`references/plugin-release.json` and report its `release_version` as the
installed overall plugin release. Do not infer the release from `SKILL.md`
`metadata.version`; those values version individual skill contracts. Include
the release reference's update command when the user asks how to update.

<!-- BEGIN GENERATED SKILL MENU -->
For connection, entitlement, or data-readiness checks, use `/gradient-cio:gradient-setup`.

## Start
- `/gradient-cio:gradient-menu` — Browse GradientCIO skills and choose the right command. Next: gradient-setup.
- `/gradient-cio:gradient-setup` — Check connection, entitlements, contracts and data readiness. Next: gradient-menu.

Example: “Show the GradientCIO workflow menu.”

## Portfolio reports
- `/gradient-cio:gradient-portfolio-review` — Review portfolio performance, policy, exposures, risk and liquidity. Next: gradient-portfolio-attribution, gradient-decision-ic-memo.
- `/gradient-cio:gradient-portfolio-attribution` — Explain portfolio attribution or compare compatible historical and ex ante lanes. Next: gradient-portfolio-review, gradient-decision-ic-memo, gradient-allocation-study.
- `/gradient-cio:gradient-allocation-study` — Study total-plan and sleeve allocation choices. Next: gradient-decision-ic-memo.
- `/gradient-cio:gradient-liquidity-pacing` — Assess liquidity tiers, commitments, pacing and capital-call coverage. Next: gradient-decision-ic-memo.
- `/gradient-cio:gradient-portfolio-import` [Requires import scope (`portfolio:import`)] — Stage governed portfolio records for Gradient UI review or exact-preview confirmation. Next: gradient-portfolio-review.

Example: “Review our total portfolio for the quarter.”

## Public Market Portfolios
- `/gradient-cio:gradient-public-market-portfolio-review` — Review stock and ETF exposures, filing changes, risk and Signal Fit. Next: gradient-public-market-policy-rebalance.
- `/gradient-cio:gradient-public-market-policy-rebalance` — Check policy, compare models and test a hypothetical rebalance. Next: gradient-public-market-portfolio-review.

Example: “Review my stock and ETF portfolio and flag recent filing changes.”

## Decisions
- `/gradient-cio:gradient-decision-ic-memo` — Produce a sourced decision memo with recommendation and requested vote.

Example: “Draft an IC memo for this allocation change.”

## Managers
- `/gradient-cio:gradient-manager-evaluation` [On hold] — Evaluate named managers against benchmarks and portfolio fit. Next: gradient-menu.
- `/gradient-cio:gradient-idd-private-markets-pme` — Assess private-market performance against public-market equivalents. Next: gradient-decision-ic-memo.

Example: “Assess this manager against its benchmark.”

## Quick Takes
- `/gradient-cio:gradient-portfolio-lens` — Explain illustrative portfolio risk, allocation moves, stresses and diversifiers. Next: gradient-portfolio-review.
- `/gradient-cio:gradient-signal-spotlight` — Explain an unusual relative-return move and its likely driver.
- `/gradient-cio:gradient-risk-pulse` — Explain GRIP's score, path and underlying risk-pressure pillars.
- `/gradient-cio:gradient-tactical-dashboard` — Compare momentum, signals and assumptions without making an allocation call.
- `/gradient-cio:gradient-ask-gradient` — Answer one investment question with governed Gradient data. Next: gradient-portfolio-lens.

Example: “Create a Portfolio Lens Quick Take on a global 60/40.”

## On hold
- `/gradient-cio:gradient-manager-evaluation` — On hold — Product limitation: eligible live manager return-series discovery is not available on the public connector. No ETA announced. (`manager_return_series_discovery_unavailable`)
- `/gradient-cio:gradient-odd-report` — On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`)
- `/gradient-cio:gradient-odd-ddq-reconcile` — On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`)
- `/gradient-cio:gradient-odd-manager-monitor` — On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`)

Example: “Show workflows currently on hold.”

Recommend one command when the task is clear. For multi-step work, name the first command and its likely hand-off.
<!-- END GENERATED SKILL MENU -->

If the request names a clear task, recommend one command and show one example prompt. If it spans multiple
tasks, recommend the first command to run and the likely hand-off. Use `gradient-setup` only for connection,
entitlement, contract, or data-readiness diagnostics.
