# Gradient CIO — client skills

Skills for institutional allocators that turn [Gradient CIO](https://www.gradientcio.com) evidence into
decision-ready reports and one-page Quick Take canvases. Report skills deliver
branded PDFs; Quick Takes deliver square and portrait images, a LinkedIn
carousel where applicable, and matching social copy. `gradient-menu` replies
in chat without loading rendering tools. See the [Claude setup guide](https://www.gradientcio.com/claude) and [platform overview](https://www.gradientcio.com/platform).

## Skills

<!-- BEGIN GENERATED SKILL CATALOG -->
Start with `gradient-menu` to browse commands in chat or `gradient-setup` to check connection and data readiness.

### Start

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-menu` | Browse GradientCIO workflows or check the installed plugin release. Triggers: 'show the skill menu', 'list GradientCIO commands', 'help me choose a workflow', 'check the GradientCIO plugin version', 'is the GradientCIO plugin up to date'. For connection readiness use gradient-setup. | none |
| `gradient-setup` | Create a readiness report for GradientCIO access and data. Triggers: 'check GradientCIO setup', 'test connector readiness', 'which workflows are ready'. For workflow selection use gradient-menu. | none |

### Portfolio reports

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-portfolio-review` | Create a portfolio monitoring review for a board or committee. Triggers: 'review our total portfolio', 'prepare a quarterly portfolio review', 'monitor portfolio risks'. For a decision memo use gradient-decision-ic-memo. | portfolio,research,allocationStrategy,strategyLab |
| `gradient-portfolio-attribution` | Create single-lane or multi-lane portfolio attribution reports for one saved portfolio. Triggers: 'prepare an attribution report', 'run Brinson analysis', 'show sources of active return', 'compare historical and ex ante attribution'. | portfolio |
| `gradient-allocation-study` | Create a total-plan or sleeve allocation study. Triggers: 'study our total plan allocation', 'design a sleeve strategy mix', 'build an allocation'. For one-manager fit use gradient-manager-evaluation. | portfolio,research,allocationStrategy |
| `gradient-liquidity-pacing` | Create a liquidity and commitment-pacing report. Triggers: 'review portfolio liquidity', 'assess commitment pacing', 'test capital-call coverage'. | portfolio |
| `gradient-portfolio-import` | Create a provider-neutral governed portfolio import with a Gradient UI handoff or exact-preview confirmation in Claude. Triggers: 'import portfolio structure', 'import positions', 'import liquidity terms', 'import pacing plans', 'preview portfolio import'. | portfolio (Requires import scope (`portfolio:import`)) |

### Public Market Portfolios

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-public-market-portfolio-review` | Create a stock and ETF portfolio review or meeting brief. Triggers: 'review my Public Market Portfolio', 'what changed in my stock and ETF watchlist', 'check my portfolio Signal Fit'. For policy or rebalancing use gradient-public-market-policy-rebalance. | publicMarketPortfolios,research |
| `gradient-public-market-policy-rebalance` | Create a stock and ETF policy or hypothetical rebalance report. Triggers: 'check my Public Market Portfolio policy', 'show my stock portfolio policy history', 'compare to my equity model', 'simulate raising cash'. For monitoring use gradient-public-market-portfolio-review. | publicMarketPortfolios,research |

### Decisions

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-decision-ic-memo` | Create a sourced decision memo for an investment committee. Triggers: 'draft an IC memo', 'prepare an allocation vote', 'write a manager hire memo'. For portfolio monitoring use gradient-portfolio-review. | portfolio,research,allocationStrategy,strategyLab,firmFundDiligence |

### Managers

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-idd-private-markets-pme` | Create a private-markets PME report for one fund or manager. Triggers: 'run private-markets PME', 'compare this fund to public markets', 'assess PME performance'. For program construction use gradient-allocation-study. | portfolio,strategyLab |

### Quick Takes

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-portfolio-lens` | Create a Portfolio Lens Quick Take from Gradient assumptions and portfolio analytics. Triggers: 'Portfolio Lens', '60/40 risk', 'marginal move', 'stress map', 'equity dial', 'diversifier scorecard'. For a committee report use gradient-portfolio-review. | research |
| `gradient-signal-spotlight` | Create a Signal Spotlight Quick Take from Gradient relative-return signals. Triggers: 'Signal Spotlight', 'relative-value post', 'growth vs value', 'chart of the day', 'this week's market post'. | gradientSignals |
| `gradient-risk-pulse` | Create a Risk Pulse Quick Take from Gradient's GRIP risk gauge. Triggers: 'Risk Pulse', 'GRIP post', 'weekly risk reading', 'risk gauge', 'market stress post', 'this week's GRIP'. | gradientSignals |
| `gradient-tactical-dashboard` | Create a Tactical Dashboard Quick Take comparing Gradient momentum, signals and long-run assumptions. Triggers: 'tactical dashboard', 'monthly scorecard', 'TAA post', 'momentum vs value', 'where signals disagree'. | research,gradientSignals |
| `gradient-ask-gradient` | Create an Ask Gradient Quick Take answering one investment question with Gradient data. Triggers: 'Ask Gradient post', 'investment Q&A', 'one question post', 'Gradient demo post', 'turn this answer into social content'. | research,gradientSignals |

### On hold

| Skill | Produces / routes | Modules |
|---|---|---|
| `gradient-manager-evaluation` | On hold — Product limitation: eligible live manager return-series discovery is not available on the public connector. No ETA announced. (`manager_return_series_discovery_unavailable`) | strategyLab |
| `gradient-odd-report` | On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`) | firmFundDiligence,research |
| `gradient-odd-ddq-reconcile` | On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`) | firmFundDiligence |
| `gradient-odd-manager-monitor` | On hold — Operational diligence is paused by product policy. No ETA announced. (`manager_diligence_product_hold`) | firmFundDiligence |

<!-- END GENERATED SKILL CATALOG -->

The skills work together: the portfolio-construction skill selects an existing portfolio and produces
read-only decision packs for a whole sleeve; private-markets PME supplies benchmark-relative evidence for an eligible commitment; the IC memo
provides the formal 16-section vote format; and the portfolio review monitors the approved portfolio. The
portfolio attribution report provides a focused realized-versus-expected effect analysis without prescribing
portfolio changes. Public connector ODD workflows are **Paused by product policy**, even for licensed organizations. Named-manager evaluation is separately on hold because eligible live return series cannot be discovered through the connector.

## Requirements

- **GradientCIO connector** — bundled with the plugin (`https://mcp.gradientcio.com/mcp`); each user signs in
  once from their connector settings. Run gradient-setup to confirm access. The GIPS report-review skill also works from
  documents alone.
- **Python 3.11+ with Playwright (Chromium)** and poppler (`pdftoppm`, `pdfunite`) or `qpdf` to render PDFs.
  These are available in Cowork; elsewhere run `pip install playwright && python -m playwright install chromium`.
- **Matplotlib and NumPy** for Quick Take image and carousel rendering.

## Enable portfolio import

The standard connector sign-in does not grant `portfolio:import` by default. In Claude Code, use the [opt-in OAuth connector configuration](https://guides.gradientcio.com/guides/data-exchanges/claude-connector-setup#enable-portfolio-import-in-claude) and authenticate the configured entry in `/mcp`. In Desktop, Cowork, or web, grant import only if the consent flow offers it; reconnecting without that choice may leave the scope unchanged. Use Claude Code or [Gradient file imports](https://guides.gradientcio.com/guides/data-exchanges/file-imports) if the client cannot request it and the data type supports that path.

Run `gradient-setup` for the intended organization to confirm the new grant, then check `get_portfolio_import_capabilities`. OAuth consent does not replace portfolio access or exact-preview approval.

## House style

All skills render with the same `shared/render.py` (`shared/gradient_report.py` and `shared/gradient_pptx.py`) and follow `shared/report-style.md`
(cover, labels, signal levels, writing rules, file naming and delivery). Reports never change colours or fonts.

## Client branding

Reports can carry a client's name and logo with "Powered by GradientCIO"; colours and fonts never change.
Before distributing a client build: `python tools/set_branding.py --client "<Client>" --logo <logo.png|svg>`,
then run the tests with `--allow-branded` and repackage. `python tools/set_branding.py --reset` restores
Gradient branding. A single report can also be branded at run time (see `shared/report-style.md`).
