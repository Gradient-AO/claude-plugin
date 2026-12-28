# Review data map

Pass `organization_id` from the confirmed organization on every call below.
For each point read pass the selected `public_market_portfolio_id` and the
named `view`. Never mix holdings revisions across views.

| Report evidence | Tool / view | Keep with the evidence |
|---|---|---|
| Portfolio selection | `list_public_market_portfolios` | ID, `record_kind`, access mode, revision, benchmark, list status/assessments |
| Holdings | `get_public_market_portfolio` / `holdings` | Saved position basis, currency, instrument, classified and missing positions |
| Filing observations | `get_public_market_portfolio` / `changes` | Observation/window dates, baseline status, filing facts and links, coverage gaps, `baselines_advanced: false` |
| Unread changes/alerts | `get_public_market_portfolio` / `digest` | Assessment, unread changes, cached policy alerts, `acknowledged: false` |
| Holdings risk | `get_public_market_portfolio_analytics` / `exposure` | Sizing basis, region/sector/currency, concentration, cash and borrowing |
| Benchmark replay | `get_public_market_portfolio_analytics` / `relative_return` | Benchmark, window, observation count, frequency and units |
| Forward statistics | `get_public_market_portfolio_analytics` / `expected_statistics` | USD, regime, horizon, sizing and beta fallback weight; issuer risk excluded |
| Simulated risk | `get_public_market_portfolio_analytics` / `drawdown_simulation` | USD CMA, horizon, paths, signed drawdown and recovery probability limits |
| Signal Fit | `get_public_market_portfolio_analytics` / `signal_fit` | `dimension`, observation date, lookback, covered/unmapped weight and reasons |
| Flagged issuer context | `get_public_equity_fundamentals` / `get_public_equity_filing_evidence` | Authorized, verified security and specifically dated issuer evidence only |

Use the shared Public Market Portfolios contract for coverage and retry rules.
Do not treat example-only missing filing baselines as a quiet live portfolio.
