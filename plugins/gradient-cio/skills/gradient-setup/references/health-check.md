# Read-only connector health command

After saving the capabilities response, build the execution manifest:

```
python <this skill's directory>/scripts/build_health_manifest.py <this skill's directory>/references/contracts.json <plugin root>/shared/public-tools.json <capabilities-response.json> --out <health-manifest.json>
```

Resolve each listed call's dependencies, invoke it exactly once, and validate its declared probe contract. Report every skip with its reason. `mutation_not_run`, `safe_fixture_not_declared`, held tools, and unavailable tools are expected skips, not passes.
Save the selected organization's response as `capabilities_summary.json` for argument resolution.
The shared session builder is scheduled for Allocation Strategy expected statistics or, when only
Investment Due Diligence is usable, date windows. The one-call manifest does not certify both
domains; use full setup probes for that.

Never invoke a tool omitted from `calls`. This command must not start, stage, preview, confirm, commit, save, resolve, or roll back data. Include pass, fail, and skip counts in the readiness report.
Use the full self-test procedure in `contract-checks.md` for optional PME diagnostics; their paginated lookup and paired calls do not belong in the one-call-per-tool manifest.
Public Market Portfolio reads are also excluded (`optional_example_probe_only` when otherwise
callable). Use the dedicated example-only probe set on request; never substitute saved holdings.
