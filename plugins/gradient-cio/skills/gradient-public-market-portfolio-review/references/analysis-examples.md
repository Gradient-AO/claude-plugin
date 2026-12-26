# Review examples

- “Review my stock and ETF list before our meeting. What changed in filings?”
  Confirm one saved Public Market Portfolio, then distinguish observed filing changes
  from holdings without a baseline. Describe a digest alert as unread, not resolved.
- “Show me how the example portfolio has done against its benchmark.” Identify the
  canonical example by `record_kind: "example"` and label the output
  **Illustrative, Gradient Maintained — demo data, not the client's holdings or managers**.
  If the current-weights replay is unavailable, state the returned reason. If present,
  describe the dated replay, not an actual track record.
- “Summarize the sector Signal Fit for our stock portfolio.” Check the requested
  dimension against the schema, use its snapshot date and lookback, and disclose the
  weight the snapshot did not cover. An uncovered holding is not a neutral signal.
- “Review the total plan across public and private assets.” Route to
  `gradient-portfolio-review`; this is not the stock/ETF workspace.
