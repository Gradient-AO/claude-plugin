# GRIP interpretation

Use the published GRIP Index (`current.gripScore`, returned `stance` and band)
for the headline and `history[].gripScore` for comparisons. The macro composite
reports the same metric at `sources.grip.current.gripScore`. The glossary at
`gradient://contracts/metric-glossary` defines `macro.grip.published_score`
and `macro.grip.absolute_score`.
GRIP measures current risk pressure: higher means more pressure, and changes
are score points, not percents. It is not a forecast, probability, timing
signal, or investment recommendation. GRIP Outlook is a separate conditional
drawdown-probability model; use it only when requested and when its own evidence
and publication gates pass.

Do not substitute calibration diagnostics for the published score. `gssAbsolute`
maps standardized pressure to the score scale without ranking it against recent
history. `empiricalGss` is a bounded score based on the rank in
methodology-consistent history; `percentileRank` is a fraction from 0 to 1.
For example, `1.0` is the 100th percentile of that calibration sample, not a
100% probability of loss; an empirical score of 99 need not mean the headline
is 99. The published score can use a parametric, empirical,
or blended mapping; retain the returned mode when explaining the difference.
`meanPressureZ` and contributor z-scores are standardized pressure, not score
points. Pillar weights and direction-aligned contributors explain the reading;
they are not returns, causal evidence, or valuation estimates.

Check `as_of_date`, `availability.status` and reasons, index degradation
metadata, and `validation.status` and checks before using the score. Disclose
degraded, stale, or carried-forward evidence using the observation date, not the
retrieval date. Do not use an unavailable or failed result for a headline.
`current.calibrationDiagnostics.saturationGate.saturationDetected` flags a
near-ceiling reading; a failed saturation gate or
`unexplained_calibration_saturation` means calibration does not support a normal
headline. Do not substitute `gssAbsolute` to make the headline usable, infer
meaningful change from a pinned run, or equate a ceiling score with certainty.
Use non-GRIP evidence or report the limitation if GRIP is unusable.
