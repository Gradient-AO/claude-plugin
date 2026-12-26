# Policy and hypothetical rebalance data map

Pass the confirmed `organization_id` on each call; use the list's
`public_market_portfolio_id` for the subject of each point read.

| Report evidence | Tool / view | Keep with the evidence |
|---|---|---|
| Portfolio selection | `list_public_market_portfolios` | Subject/model identity, record kind, access, revision, benchmark |
| Current holdings | `get_public_market_portfolio` / `holdings` | Saved sizing, currency, coverage and revision |
| Saved terms and assessment | `get_public_market_portfolio` / `policy` | Cash, asset-class and other returned terms; check state, limits, observed value, basis and `not_assessed` reasons |
| Statement and history | `get_public_market_portfolio` / `policy_versions` | Current `draft`/`approved` state; history snapshot, version, effective/review dates and approval only where returned |
| Model comparison | `get_public_market_portfolio_analytics` / `model_comparison` | Optional `model_portfolio_id` override; resolved model, invested/NAV weights, deltas, overlap, turnover, unmapped gaps |
| Hypothetical trades | `get_public_market_portfolio_analytics` / `rebalance_proposal` | Scenario inputs, price date/basis, tradability, signed trades, estimated costs, post-trade cash and weights, advisory checks and optional CMA delta |

Use the shared contract for revision consistency, retries and typed reasons. For
`rebalance_proposal` use `mode`, `account_value_usd`, `starting_cash_usd`,
`trading_cost_bps`, and only applicable `band_width_decimal`,
`cash_raise_target_usd` or `model_portfolio_id`. A scenario-specific check (or
an empty trade list) is not a finding of saved-policy compliance.
