# Policy and scenario examples

- “Show the policy statement and who approved it.” Use `policy` for saved terms
  and `policy_versions` for approval evidence. If history is unavailable, state
  why; if the saved terms are a draft, label the statement draft. Do not copy
  approvers or effective dates from prior versions onto newer terms.
- “Where are we outside the model?” Use the saved model association or an
  explicitly resolved model. Explain invested-weight and NAV-weight differences
  separately; don't silently drop an unmapped holding.
- “Model raising $50,000, starting with $25,000 cash in a $1 million account,
  at 10 bps.” For the selected portfolio call `rebalance_proposal` with
  `mode: "raise_cash"`, `account_value_usd: 1000000`, `starting_cash_usd: 25000`,
  `cash_raise_target_usd: 50000`, `trading_cost_bps: 10`. Report feasibility and
  post-trade cash as returned, not as instructions or a commitment.
- “Try a five percentage-point band.” Collect the other required inputs and use
  `mode: "to_band"` and `band_width_decimal: 0.05`. Do not send an unsupported
  `band_width_bps` or guess the account value. If the scenario needs a model and
  none is resolved, report the gap rather than substitute the illustrative example.
