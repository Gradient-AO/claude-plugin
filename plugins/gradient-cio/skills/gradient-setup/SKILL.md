---
name: gradient-setup
description: "Create a readiness report for GradientCIO access and data. Triggers: 'check GradientCIO setup', 'test connector readiness', 'which workflows are ready'. For workflow selection use gradient-menu."
metadata:
  version: "1.0.1"
  style_contract: "2.3.0"
  group: "Start"
  subject: "connection and readiness"
  output: "report"
  menu_order: "20"
  modules: "none"
  contracts: "none"
  handoffs: "gradient-menu"
  status: "core"
  summary: "Check connection, entitlements, contracts and data readiness."
---

# Gradient setup and readiness check

Before using any expected return, excess return, or Sharpe ratio, read `${CLAUDE_PLUGIN_ROOT}/shared/contracts/expected-return-sources.md` and apply its labels.
Use when the user is new to the Gradient skills, says "set up Gradient", "get started", "is Gradient connected", "what is ready for my organization", "check my access", "health check", "self-test", or another Gradient skill fails because the connector is missing, unauthorized or returning errors. For only "what can I do?" or
"show commands", use `gradient-menu`. Also use this readiness check after a plugin update.
The deliverable is a short branded **"Gradient Readiness Report"**, plus a three-line chat summary and two or
three prompts the user can try next. Keep the language plain: the reader may not be technical.
Read `${CLAUDE_PLUGIN_ROOT}/shared/module-scope.md`. Report Portfolio Analytics, Strategy Lab and Public Market
Portfolios separately; their IDs and access grants are not interchangeable.
## 1. Connection
1. Check that GradientCIO tools are available (search for `GradientCIO`). If none appear, the connector is not
   connected. The plugin bundles it (`https://mcp.gradientcio.com/mcp`), so tell the user to open their connector
   settings, find **GradientCIO** and sign in. Still produce the PDF with signal `not_ready` and the steps to fix.
   If Claude reports `tool_discovery_unavailable`, distinguish that temporary catalog failure from a missing sign-in.
   If capability discovery is callable and says a named tool is available in this organization but Claude cannot find it,
   search for the exact tool name after refreshing the connector and starting a new conversation.
2. Call `list_organizations`. An auth error means the sign-in expired or lacks scopes: ask the user to reconnect.
   If exactly one organization is returned and none was requested, use it. If the user names an organization, use its
   unambiguously matched returned ID. If several are returned and none was named, or the named organization cannot
   be resolved, ask which to check and wait before any organization-scoped call. Do not silently use the OAuth-bound
   default when several choices exist. Record `licensed_modules` and `role`.
## 2. Access and data readiness
1. Call `get_gradient_capabilities` with the `organization_id` and `detail: "summary"`, omitting `scope`. Never call `detail: "full"` without an explicit `tools` array of up to 10 tool names (pass `tools: []` for chart packs only):
   - `product_entitlements` = commercial licenses; `capability_access_modes` = each capability's `live`,
     `illustrative`, or `unavailable` access basis; `effective_capabilities` = whether that mode is usable,
     including bounded illustrative access; each tool's `access_mode` and `available` are the final invocation
     basis and decision. Require all three maps and treat a false entitlement plus an `illustrative` capability
     mode as evaluation access, never as live licensed access;
   - `backend_readiness`, `version`;
   - `contract_identity.compatibility_epoch`;
   - per tool: `entitled`, `available`, `scoped`, `healthy`, `data_ready`, `availability_reason` (when present; summary rows for scope-gated tools may omit `availability_reason` while populating `missing_oauth_scopes`),
     `missing_oauth_scopes`;
   - `coverage[]`: domain, status (`available`, `conditional`, `unavailable`), `as_of`.
   Summary intentionally omits per-backend readiness. Request `detail: "full"` only with an explicit
   `tools` array of up to 10 names when diagnosing those details; pass `tools: []` for chart packs only.
   Verify that the returned `organization_context.clerk_organization_id` matches the selected organization.
   If a probe returns assumption-set metadata, `selection_basis: "none"` with a system baseline means a default
   fallback, not an explicit or saved selection. An assumption-set catalog has no aggregate data vintage;
   do not present its retrieval time as the assumptions' source date.
2. Save the summary response, then validate the machine-readable `minimum_connector_contract` in
   `references/contracts.json`:

   ```
   python <this skill's directory>/scripts/check_contract.py --validate-connector \
     <this skill's directory>/references/contracts.json <capabilities-response.json>
   ```

   This requires service version 0.12.0 or newer, compatibility epoch 4, 5, or 7, every required public tool, and a
   coherent `capability_access_modes` map whose modes agree with `effective_capabilities`.
   On failure, stop before skill or probe execution, mark the connector `not_ready`, quote the validator
   failure, and tell the user to update or reconnect GradientCIO. Do not replace missing connector
   calculations with local calculations.
3. Map tools to skills with `references/skill-requirements.md`. A skill is **ready** when every required tool is
   entitled, available and healthy; **partial** when optional tools are missing or a degradable call failure
   leaves independent evidence available; **paused by product policy** when `availability_reason` is `manager_diligence_product_hold` or `support_policy` marks `manager-diligence` as `held` (even when `product_entitlements.firmFundDiligence` is true and `effective_capabilities.firmFundDiligence` is false — never report a held capability as **Not licensed**); **not ready (missing OAuth scope)** when `entitled` is true but `scoped` is false, `missing_oauth_scopes` is non-empty, or `availability_reason` is `oauth_scope_required`; and **not licensed** when a required tool is not entitled (name the
   module the client would need to license). When `entitled` is false but `available` is true with
   `access_mode: "illustrative"`, report
   **Evaluation — Illustrative, Gradient Maintained — demo data, not the client's holdings or managers**,
   not Ready or Not licensed.
   Then apply `mode_requirements` for the selected allocation-study mode. Run
   `check_contract.py --validate-mode <contracts.json>
   gradient-allocation-study <mode> <capabilities-response.json> [<response-directory>]`. Without `<response-directory>`, this is a capability-only check (tools advertised and available, runtime probes unverified); pass `<response-directory>` after running the required probes to verify runtime mode readiness. Never infer that a particular view works from service liveness or grant a runtime mode pass when a required probe fails. For
   portfolio import, validate `gradient-portfolio-import governed`; for private-markets PME, validate `gradient-idd-private-markets-pme live`.
4. Apply the Public Market Portfolios access rules in `references/skill-requirements.md`. Check capability and
   view schemas without reading any saved stock/ETF holdings. Report live access separately from illustrative
   evaluation; older connectors can pass minimum readiness without supporting these new views.
5. Report status from `references/skill-requirements.md`; omit dates and do not invoke Blocked or Paused workflows. Manager evaluation requires live-series discovery; known-ID analytics do not suffice. It is a product—not connection, OAuth, or setup—limitation.
## 3. Contract self-test
Run `references/contract-checks.md`: **standard** for quick Core readiness, **full read** for self-tests and plugin updates.
The default matrix is 36 active Core read calls (3 standard, 32 full, and the 1 private-markets construction probe), or 47 with import probes. The optional PME diagnostics add a paginated fixture lookup and up to four builder/compute calls. For automation see `references/health-check.md`.
Only run the optional `public-market-portfolios` probe set on request. It uses the canonical example only, never a
saved client portfolio. Follow `references/contract-checks.md` for the two `illustrative` mode checks and typed outcomes.
The 11 optional **portfolio-import-governed** probes require an authorized source, one provider/account, and one
existing destination. Follow the detailed import contract in `references/contract-checks.md`. Readiness stops after
preview and session/history reads; never commit or roll back as part of setup.
The full set must verify expected-return provenance inputs for policy
(`user × policy_targets`), ex-ante attribution
(`user × current_actual` and `cma_implied × current_actual`), and CMA portfolio analytics
(`cma_implied × policy_targets` for this governed probe), plus Strategy Lab demo session and expected-statistics illustrative provenance (`provenance.data_scope.kind = "illustrative"`). These demo probes cannot verify live organization-owned series. For each probe, record pass, fail (with error code and HTTP status) or not run (state the entitlement, access or fixture prerequisite), and the
response `as_of`. Resolve `depends_on` arguments with `check_contract.py --resolve-args`, adding `--organization-id <selected ID>` for a multi-org response. Do not copy or invent chained IDs.

For a saved response file you can check required paths with
`python <this skill's directory>/scripts/check_contract.py <this skill's directory>/references/contracts.json <probe_id> <response.json>`.

Treat every failed probe as a finding: quote the error code, HTTP status and request ID so the user can send
it to Gradient support. Do not replace a failed result with a local calculation or infer an empty result.
## 4. Branding
Check the plugin's `branding.json`. `brand: "gradient"` with an empty `client_name` is the public default,
not a failure. For private builds use `python tools/set_branding.py`; for one report use `--brand`.
## 5. Build the report
Write and validate `report.json` (JSON block mode, see `${CLAUDE_PLUGIN_ROOT}/shared/report-style.md`). Select PDF by default;
select PPTX when the request says `PowerPoint`, `deck`, `slides` or `.pptx`; select both when it says `both`
or `board pack`. Both formats must come from the same validated `report.json`.

```
python "${CLAUDE_PLUGIN_ROOT}/shared/qa_report.py" report.json --format <pdf|pptx|both> --out "Gradient Readiness Report - <Org>" --budget <this skill's directory>/references/layout-budget.json
```

This is the canonical delivery command: it renders, checks the layout budget and
creates the review artifacts. The readiness report is operational, not
analytical. It is exempt from the four-tile analytical-band labels, page-2 key
judgments, visual-before-table rule and `Analysis —` callout requirement. Keep
its established readiness tiles and diagnostic flow.

Meta: `eyebrow` "Platform Readiness", `header_label` "Readiness Review", `title` the organization name,
`subtitle` "Access, licensed capabilities and data coverage", `completeness` = capabilities available /
capabilities reviewed. `cover_facts`: Organization, Reviewed (date) only; the cover is a title page, so
readiness, access, licensing and check detail stay in the body. `signal.label` is a plain sentence, e.g.
"Ready to use, with some skills limited".

Signal: `ready` (connected, all core skills ready, no new failures) · `partial` (connected, but some skills
partial or not licensed, or degradable failures are present) · `not_ready` (not connected, auth failed, or any
core skill not available).

Sections (soft target 4–5 pages; hard ceiling 7):

1. **Summary** (`id: executive`) — bottom line in 3 sentences; tiles: Skills ready, Partly available,
   Not licensed, Checks passed.
2. **Skills you can use** — show Core, Blocked, and Paused status first, then
   runtime readiness for Core skills. Use full-width tables. Do not pair them in `two_col`; three columns
   are too narrow side by side. Each uses Skill, What it produces, and Note;
   status is explicit in the table title or a chip when needed. For the IC memo,
   show Portfolio Analytics core readiness and `Strategy Lab supplement: <Ready
   / Not licensed (optional) / Unavailable (optional)>` separately. A missing
   Strategy Lab supplement makes the IC memo Partly available, not Not licensed.
3. **Access and data** — `coverage` block for data domains; kv block for organization, role, licensed modules,
   roster capacity, and availability of the first portfolio's five opt-in exposure sections.
4. **Connection checks** — kicker gives the pass count as a sentence; table: Check, Tool, Result (chip), As of,
   Note with `widths` `["16%","28%","12%","12%","32%"]` and `nowrap: [3]`. Then a `findings` block listing
   new failures only (severity high when a core skill is blocked, medium otherwise).
5. **Try next** — `questions` block with 3 prompts tailored to what is ready,
   e.g. "Review our total portfolio", "Build a fixed-income sleeve allocation",
   and "Build the macro briefing deck for Thursday's committee".
6. **Appendix A — Sources and methods** (`num: "A"`) — tool, as-of, validation status, payload digest for each call.

Then follow "Check and deliver" in `${CLAUDE_PLUGIN_ROOT}/shared/report-style.md`. Apply the
canonical QA command's specific repair levers and rerun it until clean.

## 6. Offer next steps
- Do not offer Paused or Blocked workflows as runnable.
- If something is not licensed, say which module unlocks it; do not upsell beyond that.
