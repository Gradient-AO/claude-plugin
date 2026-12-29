"""Connector manifest and contract-checker CLI regressions."""

import calendar
import json
import pathlib
import re
import subprocess
import sys
import tempfile

from suites.harness import (
    CONTRACTS,
    CONTRACT_CHECKER,
    CONTRACT_CHECKS,
    FIX,
    PUBLIC_TOOLS,
    SETUP_SKILL,
    SHARED_MODULE_SCOPE,
    SKILL_REQUIREMENTS,
    approximately_equal,
    check,
    validate_contract_manifest,
)

HEALTH_MANIFEST_BUILDER = (
    SETUP_SKILL.parent / "scripts" / "build_health_manifest.py"
)
PUBLIC_MARKET_TOOLS = {
    "list_public_market_portfolios",
    "get_public_market_portfolio",
    "get_public_market_portfolio_analytics",
}
PROBE_ENVELOPE = {
    "provenance": {
        "as_of": "2026-09-30",
        "source_as_of": "2026-09-30",
        "freshness": {"status": "current"},
    },
    "validation": {"status": "passed"},
}


def setup_probe_cli(*args):
    return subprocess.run(
        [sys.executable, str(CONTRACT_CHECKER), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )


def workspace_capabilities(idd, allocation, organization_id="org_example"):
    contracts = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    tools = set(contracts["minimum_connector_contract"]["required_tools"])
    tools.add("get_strategy_lab_private_markets_pme")
    flags = {"portfolio": True, "strategyLab": idd, "allocationStrategy": allocation}
    return {
        "version": "0.12.0",
        "contract_identity": {"compatibility_epoch": 7},
        "organization_context": {"clerk_organization_id": organization_id},
        "product_entitlements": dict(flags),
        "effective_capabilities": dict(flags),
        "capability_access_modes": {
            capability: "live" if granted else "unavailable"
            for capability, granted in flags.items()
        },
        # Deliberately advertise tools even for single-license callers: the shared
        # builder's visibility must not authorize its other domain.
        "tools": [{"name": tool, "available": True, "access_mode": "live"} for tool in sorted(tools)],
    }


def check_allocation_recipe_owner():
    step = {
        "tool": "get_capital_market_assumptions",
        "inputHandoff": "inline_factor_weights",
        "requiredResultBlocks": ["point_statistics"],
    }
    response = {
        "detail": "full",
        "allocation_recipes": [{
            "action_id": "allocation-simulate",
            "recipe": {
                "analysisScope": "ad_hoc_inline_allocation",
                "portfolioDependency": "none",
                "steps": [step],
            },
        }],
    }
    with tempfile.TemporaryDirectory() as name:
        path = pathlib.Path(name) / "allocation_recipes.json"
        for owner, expected_code in (("backend_analytics", 0), ("server", 0), ("gradient-mcp", 1)):
            step["numericTransformOwner"] = owner
            path.write_text(json.dumps(response), encoding="utf-8")
            result = setup_probe_cli(CONTRACTS, "allocation_recipes", path)
            check(
                result.returncode == expected_code
                and (expected_code == 0 or f"got {owner!r}" in result.stdout),
                f"allocation recipe probe handles {owner!r}: {result.stdout.strip()}",
            )


def check_setup_organization_selection():
    with tempfile.TemporaryDirectory() as name:
        directory = pathlib.Path(name)
        org_path = directory / "orgs.json"
        first = {"id": "org_example_office", "name": "Example Office", "is_default": True}
        second = {"id": "org_example_treasury", "name": "Example Treasury", "is_default": False}

        def resolve(*extra):
            return subprocess.run(
                [
                    sys.executable, str(CONTRACT_CHECKER), "--resolve-args",
                    str(CONTRACTS), "capabilities_summary", name, *extra,
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )

        org_path.write_text(json.dumps({"organizations": [first, second]}), encoding="utf-8")
        ambiguous = resolve()
        explicit = resolve("--organization-id", second["id"])
        invalid = resolve("--organization-id", "org_example_unknown")
        org_path.write_text(json.dumps({"organizations": [first]}), encoding="utf-8")
        single = resolve()
        check(
            ambiguous.returncode == 1 and "multiple organizations" in ambiguous.stdout,
            "setup argument resolution requires a choice even when one of several orgs is the default",
        )
        check(
            explicit.returncode == 0 and json.loads(explicit.stdout)["organization_id"] == second["id"],
            "setup sends the explicitly selected non-default organization",
        )
        check(
            invalid.returncode == 1 and "must match exactly one" in invalid.stdout,
            "setup rejects an organization that was not returned",
        )
        check(
            single.returncode == 0 and json.loads(single.stdout)["organization_id"] == first["id"],
            "setup uses the sole returned organization",
        )


def reconcile_connector_tool_surface(public_tools, surface):
    advertised = list(surface.get("advertised_tools", []))
    exclusions = surface.get("exclusions", {})
    bundle_exclusions = list(exclusions.get("unused_import_bundle_lifecycle", []))
    stale_direct_calls = list(exclusions.get("stale_direct_call_tools", []))
    expected_stale_direct_calls = {
        "get_diligence_roster_funds",
        "get_fund_diligence_monitoring",
        "get_fund_diligence_review",
        "get_manager_diligence_findings",
    }
    excluded = set(bundle_exclusions)
    public_set = set(public_tools)
    advertised_set = set(advertised)
    errors = []
    if advertised != sorted(advertised_set):
        errors.append("advertised_tools must be unique sorted strings")
    if stale_direct_calls != sorted(set(stale_direct_calls)):
        errors.append("stale_direct_call_tools must be unique sorted strings")
    if set(stale_direct_calls) != expected_stale_direct_calls:
        errors.append("stale direct-call policy mismatch")
    stale_exclusions = sorted(excluded - advertised_set)
    if stale_exclusions:
        errors.append(f"stale exclusions not on server: {stale_exclusions}")
    advertised_stale_calls = sorted(set(stale_direct_calls) & advertised_set)
    if advertised_stale_calls:
        errors.append(
            f"stale direct-call tools advertised by server: {advertised_stale_calls}"
        )
    leaked_exclusions = sorted(excluded & public_set)
    if leaked_exclusions:
        errors.append(f"excluded tools present in public-tools.json: {leaked_exclusions}")
    leaked_stale_calls = sorted(set(stale_direct_calls) & public_set)
    if leaked_stale_calls:
        errors.append(
            f"stale direct-call tools present in public-tools.json: {leaked_stale_calls}"
        )
    unaccounted_server_tools = sorted(advertised_set - (public_set | excluded))
    if unaccounted_server_tools:
        errors.append(f"unaccounted server tools: {unaccounted_server_tools}")
    missing_from_server = sorted(public_set - advertised_set)
    if missing_from_server:
        errors.append(f"plugin tools absent from server surface: {missing_from_server}")
    return errors


def health_manifest_contract():
    result = subprocess.run(
        [
            sys.executable,
            str(HEALTH_MANIFEST_BUILDER),
            str(CONTRACTS),
            str(PUBLIC_TOOLS),
            str(FIX / "setup.json"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    check(result.returncode == 0, "read-only health manifest builds")
    if result.returncode != 0:
        return
    manifest = json.loads(result.stdout)
    calls = manifest["calls"]
    skips = manifest["skips"]
    catalog = json.loads(PUBLIC_TOOLS.read_text(encoding="utf-8"))["tools"]
    mutation_tools = {
        row["tool"]
        for row in skips
        if row["reason"] == "mutation_not_run"
    }
    called_tools = [row["tool"] for row in calls]
    check(
        manifest["counts"]["catalog_tools"] == len(catalog)
        and len(calls) + len(skips) == len(catalog),
        "health manifest accounts for every plugin tool",
    )
    check(
        len(called_tools) == len(set(called_tools)),
        "health manifest calls each safe tool at most once",
    )
    check(
        "get_strategy_lab_private_markets_pme" not in called_tools,
        "the one-call health manifest excludes optional PME fixture chains",
    )
    check(
        "list_manager_return_series" not in called_tools
        and {"tool": "list_manager_return_series", "reason": "safe_fixture_not_declared"} in skips,
        "the cataloged manager series discovery tool is not probed while manager evaluation is on hold",
    )
    check(
        PUBLIC_MARKET_TOOLS.isdisjoint(called_tools)
        and PUBLIC_MARKET_TOOLS <= {
            row["tool"] for row in skips if row["reason"] == "optional_example_probe_only"
        },
        "default health manifest never calls Public Market Portfolio tools",
    )
    check(
        "get_public_equity_fundamentals" not in called_tools
        and {
            "tool": "get_public_equity_fundamentals",
            "reason": "safe_fixture_not_declared",
        } in skips,
        "the health manifest skips issuer fundamentals without a setup fixture",
    )
    check(
        not mutation_tools.intersection(called_tools)
        and {
            "commit_portfolio_import",
            "rollback_portfolio_import_bundle",
            "save_strategy_lab_scenario",
        }.issubset(mutation_tools),
        "health manifest never calls mutation handlers",
    )


def check_public_market_example():
    example_id = "00000000-0000-4000-8000-000000000022"
    saved = {"public_market_portfolio_id": "00000000-0000-4000-8000-000000000033",
             "record_kind": "saved", "access_mode": "live"}
    example = {"public_market_portfolio_id": example_id, "record_kind": "example",
               "access_mode": "illustrative"}
    with tempfile.TemporaryDirectory() as name:
        directory = pathlib.Path(name)

        def save(probe_id, payload):
            path = directory / f"{probe_id}.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            return path

        def resolve(probe_id):
            return setup_probe_cli("--resolve-args", CONTRACTS, probe_id, directory,
                                   "--organization-id", "org_example_treasury")

        save("orgs", {"organizations": [{"id": "org_other"}, {"id": "org_example_treasury"}]})
        discovery = {"portfolios": [saved, example], "portfolio_provenance": {"source": "illustrative_example"},
                     "access_mode": "illustrative", "status": "available", "reason": None}
        save("public_market_example", discovery)
        result = resolve("public_market_rebalance_proposal")
        check(result.returncode == 0 and json.loads(result.stdout) == {
            "organization_id": "org_example_treasury",
            "public_market_portfolio_id": example_id,
            "view": "rebalance_proposal",
            "mode": "to_target",
            "account_value_usd": 1_000_000,
            "starting_cash_usd": 20_000,
            "trading_cost_bps": 10,
        }, "Public Market setup uses the discovered example, organization and exact research inputs")
        signal = resolve("public_market_signal_fit")
        check(signal.returncode == 0 and json.loads(signal.stdout).get("dimension") == "sector",
              "Public Market Signal Fit probe sends the exact dimension argument")

        for rows, mode, exit_code, diagnostic in (
            ([saved], "live", 2, "no canonical"),
            ([saved], "illustrative", 1, "requires a canonical example"),
            ([example, example], "illustrative", 1, "exactly one"),
        ):
            save("public_market_example", {**discovery, "portfolios": rows, "access_mode": mode})
            selected = resolve("public_market_holdings")
            check(selected.returncode == exit_code and diagnostic in selected.stdout,
                  f"Public Market setup handles invalid or absent example: {selected.stdout.strip()}")

        save("public_market_example", discovery)
        digest = {"view": "digest", "portfolio": example, "status": "unavailable",
                  "reason": "assessment_pending", "revision": "2025-01-01T00:00:00Z",
                  "assessment": {"state": "not_assessed"}, "acknowledged": False,
                  "changes": [], "policy_alerts": []}
        versions = {"view": "policy_versions", "portfolio": example, "status": "available",
                    "reason": None, "policy_status": "draft", "versions": [],
                    "current_version_number": None, "updated_at": "2025-01-01T00:00:00Z",
                    "policy_revision": None}
        for probe_id, response, expected in (
            ("public_market_digest", digest, 0),
            ("public_market_digest", {**digest, "reason": None}, 1),
            ("public_market_digest", {**digest, "acknowledged": True}, 1),
            ("public_market_digest", {**digest, "portfolio": {**example, "public_market_portfolio_id": "wrong"}}, 1),
            ("public_market_policy_versions", versions, 0),
            ("public_market_policy_versions", {**versions, "policy_status": "approved"}, 1),
        ):
            probe = setup_probe_cli(CONTRACTS, probe_id, save(probe_id, response))
            check(probe.returncode == expected, f"Public Market probe validates {probe.stdout.strip()}")

        capabilities = {
            "product_entitlements": {"publicMarketPortfolios": False},
            "capability_access_modes": {"publicMarketPortfolios": "illustrative"},
            "effective_capabilities": {"publicMarketPortfolios": True},
            "tools": [{"name": tool, "available": True} for tool in sorted(PUBLIC_MARKET_TOOLS)],
        }
        for skill in ("gradient-public-market-portfolio-review", "gradient-public-market-policy-rebalance"):
            result = setup_probe_cli("--validate-mode", CONTRACTS, skill, "illustrative", save("capabilities", capabilities))
            check(result.returncode == 0 and "runtime probes unverified" in result.stdout,
                  f"{skill} checks illustrative capability without inferring data readiness")
        save("public_market_example", {**discovery, "portfolios": [saved], "access_mode": "live"})
        result = setup_probe_cli("--validate-mode", CONTRACTS, "gradient-public-market-portfolio-review",
                                 "illustrative", save("capabilities", capabilities), directory)
        check(result.returncode == 2 and "no canonical" in result.stdout,
              "Public Market mode never falls back to actual saved holdings")


def contract_manifest():
    check_setup_organization_selection()
    check_public_market_example()
    check_allocation_recipe_owner()
    check_pme_fixture_resolution()
    check_strategy_demo_resolution()
    check_attribution_window_resolution()
    """Validate the active connector manifest and setup guidance."""
    contracts = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    probes = contracts["probes"]
    by_id = {probe["id"]: probe for probe in probes}
    probe_ids = set(by_id)
    minimum = contracts["minimum_connector_contract"]
    modes = contracts["mode_requirements"]
    public_catalog = json.loads(PUBLIC_TOOLS.read_text(encoding="utf-8"))
    public_tools = public_catalog.get("tools", [])

    check(
        len(probes) == len(probe_ids),
        "active connector probe IDs are unique",
    )
    set_counts = {
        name: sum(probe.get("set") == name for probe in probes)
        for name in (
            "standard",
            "full",
            "optional",
            "construction-private-markets",
            "portfolio-import-governed",
            "public-market-portfolios",
        )
    }
    check(
        set_counts
        == {
            "standard": 3,
            "full": 32,
            "optional": 5,
            "construction-private-markets": 1,
            "portfolio-import-governed": 11,
            "public-market-portfolios": 13,
        },
        f"active connector probe sets have expected counts ({set_counts})",
    )
    setup_guidance = SETUP_SKILL.read_text(encoding="utf-8")
    contract_guidance = CONTRACT_CHECKS.read_text(encoding="utf-8")
    normalized_setup_guidance = " ".join(setup_guidance.split())
    normalized_contract_guidance = " ".join(contract_guidance.split())
    normalized_requirements = " ".join(
        SKILL_REQUIREMENTS.read_text(encoding="utf-8").split()
    )
    core_reads = sum(set_counts[name] for name in ("standard", "full", "construction-private-markets"))
    with_import = core_reads + set_counts["portfolio-import-governed"]
    check(
        f"up to {core_reads} Core reads" in normalized_setup_guidance
        and f"or {with_import} with import probes" in normalized_setup_guidance
        and "a paginated fixture lookup and up to four builder/compute calls"
        in normalized_setup_guidance
        and "`full`: 32 additional Core reads" in normalized_contract_guidance
        and "`optional`: 5 private-markets PME probes"
        in normalized_contract_guidance,
        "setup probe counts are derived from the active contract manifest",
    )
    check(
        "Pass the chosen `organization_id` from `list_organizations` to `list_portfolios`"
        in normalized_requirements
        and "Verify the returned organization matches the chosen ID"
        in normalized_requirements,
        "portfolio listing guidance uses the explicit organization and verifies the response",
    )

    check(
        public_catalog.get("generated") is True
        and public_catalog.get("source")
        == "active repo contract/probe closure for mcp.gradientcio.com"
        and public_catalog.get("scope") == "plugin_referenced_tools"
        and len(public_tools) == 56
        and public_tools == sorted(set(public_tools)),
        "shared public-tool catalog contains 56 unique tools with explicit scope",
    )
    connector_surface = json.loads(
        (FIX / "connector-tool-surface.json").read_text(encoding="utf-8")
    )
    surface_errors = reconcile_connector_tool_surface(public_tools, connector_surface)
    check(
        not surface_errors
        and connector_surface.get("service_version") == minimum.get("minimum_service_version")
        and connector_surface.get("compatibility_epoch")
        in [minimum["compatibility_epoch"], *minimum["also_supported_compatibility_epochs"]]
        and len(connector_surface.get("advertised_tools", []))
        == len(public_tools) + len(connector_surface["exclusions"]["unused_import_bundle_lifecycle"]),
        "shared public-tool catalog accounts for every advertised connector tool and explicit exclusion"
        + (f": {surface_errors}" if surface_errors else ""),
    )
    added_tool_errors = reconcile_connector_tool_surface(
        public_tools,
        {
            **connector_surface,
            "advertised_tools": sorted(
                [*connector_surface["advertised_tools"], "unexpected_server_tool"]
            ),
        },
    )
    removed_tool_errors = reconcile_connector_tool_surface(
        public_tools,
        {
            **connector_surface,
            "advertised_tools": [
                name
                for name in connector_surface["advertised_tools"]
                if name != "list_portfolios"
            ],
        },
    )
    stale_exclusion_errors = reconcile_connector_tool_surface(
        public_tools,
        {
            **connector_surface,
            "exclusions": {
                **connector_surface["exclusions"],
                "stale_direct_call_tools": [
                    *connector_surface["exclusions"]["stale_direct_call_tools"],
                    "retired_diligence_tool",
                ],
            },
        },
    )
    check(
        any("unaccounted server tools" in err for err in added_tool_errors)
        and any("plugin tools absent from server surface" in err for err in removed_tool_errors)
        and any("stale direct-call policy mismatch" in err for err in stale_exclusion_errors),
        "connector surface reconciliation fails on tool additions, removals and stale exclusions",
    )
    manifest_errors = validate_contract_manifest(contracts, public_tools)
    check(
        not manifest_errors,
        "active contract dependencies, placeholders and public tools validate"
        + (f": {manifest_errors}" if manifest_errors else ""),
    )
    referenced_tools = {probe["tool"] for probe in probes}
    optional_public_market_probes = {
        probe["id"] for probe in probes if probe.get("set") == "public-market-portfolios"
    }
    check(
        optional_public_market_probes.isdisjoint(minimum["required_probe_ids"])
        and PUBLIC_MARKET_TOOLS.isdisjoint(minimum["required_tools"])
        and {by_id[pid]["tool"] for pid in optional_public_market_probes} == PUBLIC_MARKET_TOOLS,
        "optional Public Market Portfolio probes use exactly the existing tools and do not change minimum readiness",
    )
    referenced_tools.update(minimum.get("required_tools", []))
    for mode_group in modes.values():
        for mode in mode_group.values():
            referenced_tools.update(mode.get("required_tools", []))
    check(
        referenced_tools <= set(public_tools),
        "every active contract tool is present in the shared catalog",
    )
    check(
        contracts.get("version") == "2026-12-28"
        and minimum.get("minimum_service_version") == "0.12.0"
        and minimum.get("compatibility_epoch") == 4
        and minimum.get("also_supported_compatibility_epochs") == [5, 7]
        and set(minimum.get("required_tools", []))
        == set(minimum.get("required_response_field_paths", {}))
        and {
            f"{capability_map}.{capability}"
            for capability_map in ("product_entitlements", "effective_capabilities", "capability_access_modes")
            for capability in ("strategyLab", "allocationStrategy")
        } <= set(minimum["required_response_field_paths"]["get_gradient_capabilities"])
        and set(minimum.get("required_probe_ids", [])) <= probe_ids,
        "minimum connector contract pins version, tools, fields and probes",
    )

    removed_tools = {
        "commit_portfolio_import_bundle",
        "compare_strategy_lab_saved_scenarios",
        "create_portfolio_import_bundle",
        "get_diligence_roster_funds",
        "get_fund_diligence_monitoring",
        "get_fund_diligence_review",
        "get_peer_allocation_intelligence",
        "get_portfolio_import_bundle",
        "get_manager_diligence_brief",
        "get_manager_diligence_findings",
        "get_manager_diligence_attention_queue",
        "get_manager_monitor_evidence",
        "get_manager_odd_profile",
        "search_managers",
        "screen_managers",
        "get_firm_13f_portfolio_review",
        "preview_portfolio_import_bundle",
        "rollback_portfolio_import_run",
    }
    check(
        removed_tools.isdisjoint(public_tools)
        and removed_tools.isdisjoint(referenced_tools)
        and "capabilities_coverage" not in probe_ids
        and "roster_macro_exposure" not in probe_ids,
        "held, bundle-lifecycle and retired tools are absent",
    )

    expected_provenance = {
        "portfolio_policy": ("user", "policy_targets"),
        "portfolio_ex_ante_attribution": ("user", "current_actual"),
        "portfolio_ex_ante_attribution_cma_implied": ("cma_implied", "current_actual"),
        "cma_portfolio_analytics": ("cma_implied", "policy_targets"),
    }
    check(
        all(
            by_id[probe_id].get("expected_return_provenance", {}).get(
                "return_source"
            )
            == return_source
            and by_id[probe_id].get("expected_return_provenance", {}).get(
                "weight_basis"
            )
            == weight_basis
            for probe_id, (return_source, weight_basis) in expected_provenance.items()
        )
        and "risk_free_rate.freshness_status"
        in by_id["cma_baseline"].get("required", []),
        "setup probes verify expected-return and risk-free-rate provenance",
    )

    allocation_modes = modes.get("gradient-allocation-study", {})
    import_mode = modes.get("gradient-portfolio-import", {}).get("governed", {})
    pme_mode = modes.get("gradient-idd-private-markets-pme", {}).get("live", {})
    check(
        set(allocation_modes)
        == {
            "total_plan",
            "private_markets",
            "fixed_income",
            "global_public_equity",
            "marketable_alternatives",
            "real_assets",
        }
        and allocation_modes["private_markets"]["required_tools"]
        == ["get_private_markets_holdings"]
        and len(import_mode.get("required_tools", [])) == 11
        and len(import_mode.get("required_probe_ids", [])) == 11
        and pme_mode.get("required_tools")
        == [
            "list_portfolios",
            "get_portfolio_exposure",
            "get_benchmarks",
            "get_strategy_lab_session",
            "get_strategy_lab_private_markets_pme",
        ]
        and pme_mode.get("required_probe_ids")
        == [
            "sample_portfolio",
            "strategy_pme_exposure",
            "strategy_benchmarks",
            "strategy_pme_builder",
            "strategy_pme",
        ]
        and "rollback_portfolio_import_bundle" in public_tools,
        "allocation, governed-import and PME mode requirements match active workflows",
    )

    requirements = SKILL_REQUIREMENTS.read_text(encoding="utf-8")
    manager_evaluation = (
        SETUP_SKILL.parents[1]
        / "gradient-manager-evaluation"
        / "SKILL.md"
    ).read_text(encoding="utf-8")
    normalized_manager_evaluation = " ".join(manager_evaluation.split())
    check(
        all(status in requirements for status in ("| Core |", "| Blocked |", "| Paused |"))
        and "Do not probe Blocked or Paused workflows" in contract_guidance
        and "all eleven required tools" in requirements
        and "all twelve required tools" not in requirements
        and "| Core | gradient-idd-private-markets-pme" in requirements
        and "get_strategy_lab_private_markets_pme" in requirements
        and "desmoothed_economic" not in requirements
        and "reported_smoothed" not in requirements
        and all(tool not in contract_guidance for tool in removed_tools),
        "setup guidance reports statuses and excludes held probes",
    )
    check(
        "Complete readiness requires discovery of an eligible live manager series"
        in normalized_manager_evaluation
        and "product limitation—not a connection, OAuth, or setup failure"
        in normalized_manager_evaluation
        and "route to `gradient-setup`" not in manager_evaluation
        and "Successful point reads, compare calls, or relative-return calls"
        in requirements,
        "manager evaluation is blocked by product capability, not connector setup",
    )
    requirement_tokens = set(re.findall(
        r"\b(?:get|list|run|analyze|build|commit|compare|create|extract|log|preview|"
        r"reconcile|rollback|save|screen|search|update|upload|batch)_[a-z0-9_]+\b",
        requirements,
    ))
    documented_hold_only_tools = set(
        connector_surface.get("exclusions", {}).get("stale_direct_call_tools", [])
    )
    unknown_requirement_tools = requirement_tokens - (
        set(public_tools) | documented_hold_only_tools
    )
    check(
        not unknown_requirement_tools,
        "skill requirement tool names exist in the generated catalog"
        + (
            f": {sorted(unknown_requirement_tools)}"
            if unknown_requirement_tools
            else ""
        ),
    )
    check(
        not any(probe.get("set") == "writes" for probe in probes)
        and not any(
            isinstance(probe.get("args"), dict)
            and probe["args"].get("dry_run") is False
            for probe in probes
        ),
        "setup contract contains no write probes or commit requests",
    )

    capabilities_summary = by_id["capabilities_summary"]
    check(
        "scope" not in capabilities_summary.get("args", {})
        and capabilities_summary.get("args", {}).get("detail") == "summary"
        and capabilities_summary.get("set") == "standard"
        and capabilities_summary["contains"]["support_policy"] == {
            "domain": "manager-diligence",
            "status": "held",
            "reason": "manager_diligence_product_hold",
        },
        "standard capability probe verifies the hold without calling diligence tools",
    )
    sample_portfolio = by_id["sample_portfolio"]
    check(
        sample_portfolio["tool"] == "list_portfolios"
        and sample_portfolio.get("equals", {}).get(
            "portfolios[0].record_kind",
        )
        == "example"
        and sample_portfolio.get("equals", {}).get(
            "portfolios[0].canonical_default",
        )
        is True,
        "sample-portfolio probe verifies the canonical example",
    )
    check(
        all(
            by_id[probe_id].get("tool") == "get_macro_signals"
            and "validation.status" in by_id[probe_id].get("required", [])
            for probe_id in ("relative_returns", "grip_index")
        )
        and by_id["cftc_positioning"]["args"].get("view") == "cftc_positioning"
        and by_id["hf_crowding"]["args"].get("view") == "hedge_fund_crowding",
        "macro probes retain their public views and validation evidence",
    )

    baseline = by_id["cma_baseline"]
    correlations = by_id["cma_correlations_full_matrix"]
    analytics = by_id["cma_portfolio_analytics"]
    check(
        baseline["args"].get("envelope") == "full"
        and correlations["args"].get("envelope") == "full"
        and analytics["args"].get("risk_basis") == "economic"
        and analytics.get("equals", {}).get("analytics.risk_basis") == "economic"
        and "calculation.risk_basis" not in analytics.get("equals", {}),
        "CMA probes request full evidence and the canonical economic risk basis",
    )

    factor_currency = by_id["portfolio_factor_currency"]
    risk_contribution = by_id["portfolio_risk_contribution"]
    check(
        factor_currency["args"].get("basis") == "policy_targets"
        and "include_context" not in factor_currency["args"]
        and risk_contribution["args"].get("basis") == "policy_targets"
        and "include_context" not in risk_contribution["args"],
        "portfolio analytical includes use the top-level policy-target basis",
    )
    breakeven_paths = {
        "commitment_pacing[0].metrics.cashflow_breakeven.status",
        "commitment_pacing[0].metrics.cashflow_breakeven.period",
        "commitment_pacing[0].metrics.cashflow_breakeven.value",
    }
    minimum_exposure_paths = set(
        minimum["required_response_field_paths"]["get_portfolio_exposure"]
    )
    check(
        breakeven_paths
        <= set(by_id["portfolio_commitment_analytics"].get("required", []))
        and breakeven_paths <= minimum_exposure_paths,
        "commitment analytics requires typed cumulative breakeven evidence",
    )

    policy = by_id["portfolio_policy"]
    check(
        policy.get("equals", {}).get("risk_limits.coverage.status") == "available"
        and policy.get("equals", {}).get("risk_limits.coverage.assessed_count") == 3
        and policy.get("equals", {}).get("risk_limits.coverage.total_count") == 3
        and policy.get("equals", {}).get(
            "risk_limits.coverage.missing_reason_codes"
        )
        == []
        and policy.get("equals", {}).get(
            "risk_limits.observation_basis.configuration_status"
        )
        == "governed",
        "portfolio-policy probe verifies available governed 3-of-3 risk coverage",
    )

    return_probe_ids = (
        "portfolio_returns_summary",
        "portfolio_returns_growth",
        "portfolio_returns_rolling",
    )
    return_probes = [by_id[probe_id] for probe_id in return_probe_ids]
    base_fields = {"portfolio", "filters", "coverage", "display", "policy_benchmark"}
    check(
        all(probe["tool"] == "get_portfolio_historical_returns" for probe in return_probes)
        and all(probe["args"].get("limit") == 100 for probe in return_probes)
        and all(base_fields <= set(probe["args"].get("fields", [])) for probe in return_probes)
        and by_id["portfolio_returns_summary"]["args"].get("sections")
        == ["standard_periods", "calendar_years", "risk_metrics", "benchmark_relative"]
        and by_id["portfolio_returns_growth"]["args"].get("sections")
        == ["points", "cumulative_growth"]
        and by_id["portfolio_returns_rolling"]["args"].get("sections")
        == ["rolling", "drawdown_series"]
        and "portfolio_returns" not in by_id,
        "historical-return coverage is split into three bounded projected calls",
    )
    check(
        by_id["portfolio_returns_summary"].get("equals", {}).get(
            "calendar_years[0].year"
        )
        == 2026
        and by_id["portfolio_returns_summary"].get("equals", {}).get(
            "calendar_years[10].year"
        )
        == 2016
        and by_id["portfolio_returns_summary"].get("reconciles")
        == [{
            "left": "risk_metrics.month_count",
            "right": "coverage.selected_point_count",
            "absolute_tolerance": 0,
            "unit": "count",
        }],
        "historical-return summary retains calendar-year and numeric checks",
    )
    scope_guidance = SHARED_MODULE_SCOPE.read_text(encoding="utf-8")
    check(
        "Do not request all historical-return result sections in one call"
        in scope_guidance
        and "`points` plus `cumulative_growth`" in scope_guidance
        and "`rolling`" in scope_guidance
        and "`drawdown_series`" in scope_guidance
        and "`limit: 100`" in scope_guidance,
        "historical-return probe projections follow shared module scope",
    )

    build_paths = set(
        minimum["required_response_field_paths"]["get_strategy_lab_session"]
    )
    expected_session = by_id["strategy_expected_statistics_session"]
    expected_stats = by_id["strategy_expected_statistics"]
    date_session = by_id["strategy_date_windows_session"]
    check(
        "provenance.builder" not in build_paths
        and all(
            "provenance.builder" not in probe.get("required", [])
            and "provenance.builder" not in probe.get("equals", {})
            and probe["args"]["envelope"] == "full"
            and probe.get("equals", {}).get("provenance.data_scope.kind") == "illustrative"
            for probe in (expected_session, date_session)
        )
        and expected_session["depends_on"] == ["orgs", "capabilities_summary", "strategy_benchmarks"]
        and date_session["depends_on"] == ["orgs", "capabilities_summary", "strategy_benchmarks"]
        and expected_stats["depends_on"] == ["capabilities_summary", "strategy_expected_statistics_session"]
        and expected_stats.get("equals", {}).get("provenance.data_scope.kind") == "illustrative"
        and "cross_sectional_stats.grand_sharpe_ratio" in expected_stats.get("required", []),
        "minimum Strategy Lab session and expected-statistics probes assert illustrative provenance",
    )
    check(
        by_id["cma_regime"]["args"].get("view") == "regime"
        and by_id["portfolio_ex_ante_attribution_cma_implied"]["args"].get("return_source") == "cma_implied",
        "setup probes cover CMA regime and CMA-implied attribution",
    )
    check(
        "get_public_equity_fundamentals" not in minimum["required_tools"]
        and all(
            probe["tool"] != "get_public_equity_fundamentals"
            or probe.get("args", {}).get("view") != "peer_comparison"
            for probe in probes
        ),
        "setup does not require issuer fundamentals or probe equity peer comparison",
    )

    pme_probe_ids = {
        "strategy_pme_exposure",
        "strategy_pme_builder",
        "strategy_pme",
        "strategy_pme_sensitivity_builder",
        "strategy_pme_sensitivity",
    }
    minimum_probe_ids = set(minimum.get("required_probe_ids", []))
    pme_series_names = (
        "cash_flow_series",
        "multiples_series",
        "pme_series",
        "irr_series",
    )
    pme_series_paths = {
        f"{series}.{field}"
        for series in pme_series_names
        for field in (
            "status",
            "date_basis",
            "currency",
            "method",
            "payload_digest",
            "points",
        )
    } | set(pme_series_names)
    check(
        all(by_id[probe_id].get("set") == "optional" for probe_id in pme_probe_ids)
        and pme_probe_ids.isdisjoint(minimum_probe_ids)
        and "get_strategy_lab_private_markets_pme"
        not in minimum.get("required_tools", [])
        and "get_strategy_lab_private_markets_pme"
        not in minimum.get("required_response_field_paths", {})
        and by_id["strategy_pme"]["depends_on"] == ["capabilities_summary", "strategy_pme_builder"]
        and by_id["strategy_pme_sensitivity"]["depends_on"]
        == ["capabilities_summary", "strategy_pme_sensitivity_builder"]
        and all(
            by_id[probe_id]["equals"]["status"] == "available"
            and "strategy_lab_session" in by_id[probe_id]["non_null"]
            and by_id[probe_id]["args"]["envelope"] == "full"
            for probe_id in ("strategy_pme_builder", "strategy_pme_sensitivity_builder")
        )
        and all(
            by_id[probe_id]["equals"]["has_sufficient_data"] is True
            for probe_id in ("strategy_pme", "strategy_pme_sensitivity")
        )
        and pme_series_paths <= set(by_id["strategy_pme"].get("required", []))
        and pme_series_paths
        <= set(by_id["strategy_pme_sensitivity"].get("required", [])),
        "PME diagnostics remain useful but outside default and minimum readiness",
    )

    attribution = by_id["portfolio_attribution"]
    ex_ante = by_id["portfolio_ex_ante_attribution"]
    check(
        attribution.get("equals", {}).get("coverage.status") == "available"
        and attribution.get("equals", {}).get("method.linking")
        == "symmetric_carino"
        and attribution.get("equals", {}).get("residual.within_tolerance") is True
        and ex_ante.get("equals", {}).get("coverage.status") == "available"
        and ex_ante.get("equals", {}).get("method.linking")
        == "none_single_period"
        and ex_ante.get("equals", {}).get("residual.within_tolerance") is True,
        "portfolio attribution probes retain governed available-result checks",
    )


def check_pme_fixture_resolution():
    lookup = "strategy_pme_exposure"
    first_builder = "strategy_pme_builder"
    second_builder = "strategy_pme_sensitivity_builder"
    portfolio_id = "11111111-1111-4111-8111-111111111111"
    not_ready = {"commitment_id": "22222222-2222-4222-8222-222222222222", "pme_ready": False}
    ready = {"commitment_id": "33333333-3333-4333-8333-333333333333", "pme_ready": True}
    later_ready = {"commitment_id": "44444444-4444-4444-8444-444444444444", "pme_ready": True}
    empty_filters = dict.fromkeys(("asset_classification", "allocation_id", "manager_id", "fund_id"))

    def exposure(rows, cursor=None):
        return {
            **PROBE_ENVELOPE, "portfolio": {"portfolio_id": portfolio_id},
            "filters": empty_filters, "exposures": rows,
            "has_more": cursor is not None, "next_cursor": cursor,
        }

    with tempfile.TemporaryDirectory() as name:
        directory = pathlib.Path(name)

        def save(probe, response):
            path = directory / f"{probe}.json"
            path.write_text(json.dumps(response), encoding="utf-8")
            return path

        def args(probe, command="--resolve-args"):
            return setup_probe_cli(command, CONTRACTS, probe, directory)

        def validate(probe, response):
            return setup_probe_cli(CONTRACTS, probe, save(probe, response))

        save("orgs", {"organizations": [{"id": "org_example"}]})
        save("capabilities_summary", workspace_capabilities(True, False))
        save("sample_portfolio", {"portfolios": [{"portfolio_id": portfolio_id}]})
        lookup_args = args(lookup)
        check(
            lookup_args.returncode == 0 and json.loads(lookup_args.stdout) == {
                "organization_id": "org_example", "portfolio_id": portfolio_id, "limit": 25,
            },
            "PME fixture uses a separate unfiltered exposure request for the selected portfolio",
        )
        save(lookup, exposure([not_ready], "next-page"))
        continuation = args(lookup, "--next-page")
        incomplete = args(first_builder)
        check(
            continuation.returncode == 0
            and json.loads(continuation.stdout) == {
                **json.loads(lookup_args.stdout), "cursor": "next-page",
            }
            and incomplete.returncode == 1 and "incomplete" in incomplete.stdout,
            "PME fixture follows the server cursor and cannot skip an incomplete scan",
        )
        save(f"{lookup}.2", exposure([ready, later_ready]))
        for builder in (first_builder, second_builder):
            resolved = args(builder)
            parameters = json.loads(resolved.stdout) if resolved.returncode == 0 else {}
            check(
                parameters.get("portfolio_id") == portfolio_id
                and parameters.get("commitment_id") == ready["commitment_id"]
                and parameters.get("organization_id") == "org_example"
                and parameters.get("domain") == "private-markets-pme",
                f"{builder} uses the first eligible commitment from a later page",
            )
            response = {
                **PROBE_ENVELOPE, "status": "available", "domain": "private-markets-pme",
                "coverage": {"status": "available", "missing_reasons": []},
                "unavailable_reason": None, "strategy_lab_session": {"id": "session"},
                "source_provenance": {
                    "builder": "server", "sources": ["cash_flows"],
                    **{key: parameters.get(key) for key in ("portfolio_id", "commitment_id", "benchmark_id")},
                },
            }
            check(validate(builder, response).returncode == 0, f"{builder} validates resolved provenance")
            legacy = dict(response)
            legacy["provenance"] = {**legacy["provenance"], **legacy.pop("source_provenance")}
            check(validate(builder, legacy).returncode == 0, f"{builder} recognizes legacy builder provenance")
            for key in ("portfolio_id", "commitment_id", "benchmark_id"):
                wrong = {
                    **response, "provenance": legacy["provenance"],
                    "source_provenance": {**response["source_provenance"], key: "wrong"},
                }
                failed = validate(builder, wrong)
                check(
                    failed.returncode == 1 and f"source_provenance.{key} expected" in failed.stdout,
                    f"{builder} rejects mismatched {key} even with a matching legacy value",
                )
            unavailable = validate(builder, {
                **response, "status": "unavailable", "strategy_lab_session": None,
                "unavailable_reason": "no benchmark overlap", "error_code": "no_overlap",
                "request_id": "req-example",
            })
            compute = "strategy_pme" if builder == first_builder else "strategy_pme_sensitivity"
            blocked = args(compute)
            check(
                unavailable.returncode == 1 and "no_overlap" in unavailable.stdout
                and "req-example" in unavailable.stdout
                and blocked.returncode == 1 and "no benchmark overlap" in blocked.stdout,
                f"{builder} unavailability is a failure and blocks compute",
            )
        for builder in (first_builder, second_builder):
            (directory / f"{builder}.json").unlink()
        save(f"{lookup}.2", exposure([]))
        exhausted = args(first_builder)
        check(
            exhausted.returncode == 2 and "NOT RUN" in exhausted.stdout
            and all(args(probe).returncode == 2 for probe in (
                second_builder, "strategy_pme", "strategy_pme_sensitivity",
            )),
            "exhausting valid pages without an eligible commitment is not run for both PME pairs",
        )
        save(f"{lookup}.2", {"error": {
            "code": "exposure_unavailable", "http_status": 503, "request_id": "req-page",
        }})
        failed_page = args(first_builder)
        check(
            failed_page.returncode == 1 and all(
                value in failed_page.stdout for value in ("exposure_unavailable", "503", "req-page")
            ),
            "tool errors on later pages remain failures and retain diagnostics",
        )
        save(f"{lookup}.2", exposure([later_ready], "next-page"))
        broken_cursor = args(first_builder)
        check(
            broken_cursor.returncode == 1 and "repeated a pagination cursor" in broken_cursor.stdout,
            "a repeated cursor is a failure even if that page claims an eligible commitment",
        )


def check_strategy_demo_resolution():
    builder = "strategy_expected_statistics_session"
    smoke = "strategy_date_windows_session"
    compute = "strategy_expected_statistics"
    manager_id = "11111111-1111-4111-8111-111111111111"
    benchmark_id = "22222222-2222-4222-8222-222222222222"
    demo_catalog = {
        "demo_set_id": "strategy_lab_core",
        "manager_fund_series": [{
            "series_id": manager_id,
            "pme_commitment_id": "33333333-3333-4333-8333-333333333333",
        }],
        "benchmark_series": [{"series_id": benchmark_id}],
    }

    with tempfile.TemporaryDirectory() as name:
        directory = pathlib.Path(name)
        benchmark_path = directory / "strategy_benchmarks.json"
        benchmark_path.write_text(json.dumps({"demo_set": demo_catalog}), encoding="utf-8")
        (directory / "orgs.json").write_text(json.dumps({
            "organizations": [{"id": "org_other"}, {"id": "org_example"}],
        }), encoding="utf-8")
        summary_path = directory / "capabilities_summary.json"
        summary_path.write_text(json.dumps(workspace_capabilities(True, True)), encoding="utf-8")

        def args(probe, contracts=CONTRACTS):
            return setup_probe_cli(
                "--resolve-args", contracts, probe, directory, "--organization-id", "org_example",
            )

        selected = args(builder)
        smoke_args = args(smoke)
        check(
            selected.returncode == 0 and json.loads(selected.stdout) == {
                "domain": "expected-statistics",
                "envelope": "full",
                "organization_id": "org_example",
                "return_series_ids": [manager_id, benchmark_id],
            },
            "expected-statistics builder uses only advertised manager and benchmark return-series IDs",
        )
        check(
            smoke_args.returncode == 0 and json.loads(smoke_args.stdout) == {
                "domain": "date-windows", "organization_id": "org_example",
                "demo_set_id": "strategy_lab_core", "envelope": "full",
            },
            "builder-only date-windows smoke test requests the complete inline demo session",
        )
        session = {
            "domain": "expected-statistics",
            "form": {"selectedRecords": [{"id": manager_id}, {"id": benchmark_id}]},
        }
        builder_response = {
            **PROBE_ENVELOPE, "status": "available", "domain": "expected-statistics",
            "strategy_lab_session": session, "coverage": {"status": "available"},
            "provenance": {**PROBE_ENVELOPE["provenance"], "data_scope": {"kind": "illustrative"}},
        }
        (directory / f"{builder}.json").write_text(
            json.dumps(builder_response), encoding="utf-8",
        )
        smoke_path = directory / f"{smoke}.json"
        full_response = {
            "status": "available", "domain": "date-windows",
            "strategy_lab_session": {"form": {"selectedRecords": [{"id": manager_id}]}},
            "coverage": {"status": "available"},
            "provenance": {
                "as_of": "2026-12-01", "source_as_of": "2026-11-30",
                "data_scope": {"kind": "illustrative"}, "freshness": {"status": "current"},
                "reproducibility": {"payload_digest": "sha256:example"},
            },
            "validation": {"status": "passed"},
        }
        smoke_path.write_text(json.dumps(full_response), encoding="utf-8")
        smoke_validation = setup_probe_cli(CONTRACTS, smoke, smoke_path)
        check(
            smoke_validation.returncode == 0,
            "smoke validation accepts the complete inline response and its provenance",
        )
        compute_args = args(compute)
        check(
            compute_args.returncode == 0
            and json.loads(compute_args.stdout) == {"strategy_lab_session": session},
            "expected-statistics compute receives the selected-series session unchanged, never the smoke session",
        )
        for idd, allocation in ((False, False), (True, False), (False, True), (True, True)):
            capabilities = workspace_capabilities(idd, allocation)
            summary_path.write_text(json.dumps(capabilities), encoding="utf-8")
            allocation_args, idd_args, compute_args = (args(probe) for probe in (builder, smoke, compute))
            pme = setup_probe_cli(
                "--validate-mode", CONTRACTS, "gradient-idd-private-markets-pme", "live", summary_path,
            )
            health = subprocess.run(
                [sys.executable, str(HEALTH_MANIFEST_BUILDER), str(CONTRACTS), str(PUBLIC_TOOLS), str(summary_path)],
                capture_output=True, text=True, encoding="utf-8", check=True,
            )
            calls = {row["tool"]: row["probe_id"] for row in json.loads(health.stdout)["calls"]}
            check(
                allocation_args.returncode == compute_args.returncode == (0 if allocation else 2)
                and idd_args.returncode == (0 if idd else 2)
                and pme.returncode == (0 if idd else 1)
                and calls.get("get_strategy_lab_session") == (builder if allocation else smoke if idd else None)
                and (calls.get("get_strategy_lab_expected_statistics") == compute) is allocation,
                f"workspace access IDD={idd}, Allocation={allocation} controls probe arguments, health and PME",
            )
        capabilities = workspace_capabilities(False, False)
        capabilities["effective_capabilities"]["allocationStrategy"] = True
        capabilities["capability_access_modes"]["allocationStrategy"] = "illustrative"
        summary_path.write_text(json.dumps(capabilities), encoding="utf-8")
        check(
            args(builder).returncode == 0 and args(smoke).returncode == 2,
            "illustrative expected-statistics access does not require the paid license or unlock IDD",
        )
        capabilities["capability_access_modes"].pop("allocationStrategy")
        summary_path.write_text(json.dumps(capabilities), encoding="utf-8")
        split_missing = setup_probe_cli("--validate-connector", CONTRACTS, summary_path)
        check(
            split_missing.returncode == 1
            and "capability_access_modes.allocationStrategy" in split_missing.stdout,
            "connector contract rejects missing Allocation Strategy metadata rather than treating it as unlicensed",
        )
        summary_path.write_text(json.dumps(workspace_capabilities(True, True, "org_other")), encoding="utf-8")
        wrong_org = args(builder)
        check(
            wrong_org.returncode == 1 and "does not match the selected organization" in wrong_org.stdout,
            "shared builder does not reuse readiness from another organization",
        )
        summary_path.write_text(json.dumps(workspace_capabilities(True, True)), encoding="utf-8")
        benchmark_path.write_text(
            json.dumps({"demo_set": {**demo_catalog, "benchmark_series": []}}), encoding="utf-8",
        )
        missing_series = args(builder)
        check(
            missing_series.returncode == 1 and "demo_set.benchmark_series[0].series_id" in missing_series.stdout,
            "expected-statistics resolution fails when catalog IDs are missing without falling back to demo_set_id",
        )
        mixed = json.loads(CONTRACTS.read_text(encoding="utf-8"))
        next(probe for probe in mixed["probes"] if probe["id"] == builder)["args"]["demo_set_id"] = "strategy_lab_core"
        mixed_path = directory / "contracts.json"
        mixed_path.write_text(json.dumps(mixed), encoding="utf-8")
        (directory / "public-tools.json").write_bytes(PUBLIC_TOOLS.read_bytes())
        mixed_args = args(builder, mixed_path)
        check(
            mixed_args.returncode == 1 and "never send both demo_set_id and return_series_ids" in mixed_args.stdout,
            "argument resolver rejects a manifest that combines the two Strategy Lab selector forms",
        )


def check_attribution_window_resolution():
    summary = "portfolio_attribution"
    periods = "portfolio_attribution_periods"
    portfolio_id = "11111111-1111-4111-8111-111111111111"
    final_date = "2026-11-30"

    with tempfile.TemporaryDirectory() as name:
        directory = pathlib.Path(name)

        def save(probe, response):
            path = directory / f"{probe}.json"
            path.write_text(json.dumps(response), encoding="utf-8")
            return path

        save("orgs", {"organizations": [{"id": "org_example"}]})
        save("sample_portfolio", {"portfolios": [{"portfolio_id": portfolio_id}]})
        for selected_date in ("2026-09-30", final_date):
            save("portfolio_returns_summary", {
                "coverage": {"selected_end_date": selected_date, "source_end_date": "2026-12-31"},
                "provenance": {"as_of": "2026-12-12"},
            })
            for probe in (summary, periods):
                result = setup_probe_cli("--resolve-args", CONTRACTS, probe, directory)
                request = json.loads(result.stdout) if result.returncode == 0 else {}
                check(
                    request.get("portfolio_id") == portfolio_id
                    and request.get("organization_id") == "org_example"
                    and request.get("end_date") == selected_date
                    and request.get("trailing_months") == 12
                    and "start_date" not in request,
                    f"{probe} requests exactly 12 trailing months through {selected_date} from selected history",
                )

        months = [(2025, 12)] + [(2026, month) for month in range(1, 12)]
        observed_periods = [
            {"period_date": f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"}
            for year, month in months
        ]
        observed_periods[0].update(dict.fromkeys((
            "linked_total_effect", "cumulative_linked_allocation_effect",
            "cumulative_linked_selection_effect", "cumulative_linked_interaction_effect",
            "cumulative_linked_total_effect",
        ), 0.01))
        shared = {
            **PROBE_ENVELOPE,
            "portfolio": {"portfolio_id": portfolio_id, "record_kind": "example"},
            "coverage": {"status": "available"},
            "period": {
                "required_period_count": 12, "observed_period_count": 12,
                "requested_end_date": final_date, "observed_end_date": final_date,
            },
        }
        summary_response = {
            **shared,
            "method": {
                "name": "realized_brinson_fachler", "model": "brinson_fachler",
                "interaction": "reported_separately", "linking": "symmetric_carino",
            },
            "basis": {"effect_unit": "decimal_fraction"},
            "currency": {"calculation_currency": "USD"},
            "summary": {"total_attribution": 0.01},
            "residual": {"within_tolerance": True},
            "segments": [{"total_effect": 0.01}],
            "diagnostics": {},
        }

        def validate(probe, response):
            return setup_probe_cli(CONTRACTS, probe, save(probe, response))

        periods_response = {**shared, "periods": observed_periods}
        for probe, response in ((summary, summary_response), (periods, periods_response)):
            check(validate(probe, response).returncode == 0, f"{probe} accepts the complete example window")
            for field, wrong in (
                ("required_period_count", 13), ("observed_period_count", 11),
                ("observed_end_date", "2026-10-31"),
            ):
                failed = validate(probe, {**response, "period": {**shared["period"], field: wrong}})
                check(
                    failed.returncode == 1 and f"period.{field} expected" in failed.stdout,
                    f"{probe} rejects an incorrect {field}",
                )
        failed = validate(periods, {**periods_response, "periods": observed_periods[:-1]})
        check(
            failed.returncode == 1 and "periods[11].period_date" in failed.stdout,
            "projected attribution cannot pass when its last month is omitted",
        )
        save("portfolio_returns_summary", {"coverage": {"source_end_date": final_date}})
        missing = setup_probe_cli("--resolve-args", CONTRACTS, summary, directory)
        check(
            missing.returncode == 1 and "no non-null coverage.selected_end_date" in missing.stdout,
            "attribution resolution does not substitute a date when selected history is missing",
        )


def contract_checker_static_edges():
    def contracts(assertion):
        return {
            "probes": [
                {
                    "id": "numeric",
                    "tool": "example_tool",
                    "args": {},
                    "required": [],
                    **assertion,
                }
            ]
        }

    bounded_errors = validate_contract_manifest(
        contracts(
            {
                "approx": {
                    "result.value": {
                        "expected": 0.1,
                        "absolute_tolerance": 1e-9,
                        "unit": "decimal_fraction",
                    }
                },
                "reconciles": [
                    {
                        "left": "result.total",
                        "right": "result.parts",
                        "relative_tolerance": 1e-8,
                        "unit": "decimal_fraction",
                    }
                ],
            }
        ),
        ["example_tool"],
    )
    check(
        bounded_errors == [],
        "contract manifest accepts bounded numeric assertions",
    )

    invalid_errors = validate_contract_manifest(
        contracts(
            {
                "approx": {
                    "result.value": {
                        "expected": float("inf"),
                    }
                }
            }
        ),
        ["example_tool"],
    )
    check(
        any("requires unit" in error for error in invalid_errors)
        and any("expected is not finite" in error for error in invalid_errors)
        and any(
            "requires a finite non-negative tolerance" in error
            for error in invalid_errors
        ),
        "contract manifest rejects unbounded or unitless numeric assertions",
    )

    assertion = {
        "absolute_tolerance": 1e-6,
        "relative_tolerance": 0,
    }
    check(
        approximately_equal(1.0, 1.0000001, assertion)
        and not approximately_equal(float("nan"), 1.0, assertion),
        "approximate comparison rejects non-finite values",
    )


def contract_checker():
    with tempfile.TemporaryDirectory() as directory:
        temp = pathlib.Path(directory)
        contracts = {
            "envelope": [],
            "minimum_connector_contract": {
                "minimum_service_version": "0.10.0",
                "compatibility_epoch": 4,
                "also_supported_compatibility_epochs": [5],
                "required_tools": ["preview_tool", "source_tool"],
                "required_response_field_paths": {
                    "preview_tool": ["receipt_id"],
                    "source_tool": ["run_id"],
                },
                "required_probe_ids": ["source", "preview"],
            },
            "mode_requirements": {
                "test-skill": {
                    "test-mode": {
                        "required_tools": ["preview_tool"],
                        "required_probe_ids": ["preview"],
                    }
                }
            },
            "probes": [
                {
                    "id": "source",
                    "tool": "source_tool",
                    "args": {},
                    "required": ["run_id"],
                },
                {
                    "id": "preview",
                    "tool": "preview_tool",
                    "set": "writes",
                    "depends_on": ["source"],
                    "args": {"reconciliation_id": "<source:run_id>"},
                    "required": ["receipt_id"],
                    "non_null": ["receipt_id"],
                    "equals": {"dry_run": True, "committed": False},
                },
            ],
        }
        contract_path = temp / "contracts.json"
        contract_path.write_text(json.dumps(contracts), encoding="utf-8")
        (temp / "public-tools.json").write_text(
            json.dumps({
                "generated": True,
                "tools": ["preview_tool", "source_tool"],
            }),
            encoding="utf-8",
        )
        (temp / "source.json").write_text(
            json.dumps({"run_id": "11111111-1111-4111-8111-111111111111"}),
            encoding="utf-8",
        )
        pass_path = temp / "pass.json"
        pass_path.write_text(
            json.dumps({"receipt_id": "receipt", "dry_run": True, "committed": False}),
            encoding="utf-8",
        )
        null_path = temp / "null.json"
        null_path.write_text(
            json.dumps({"receipt_id": None, "dry_run": True, "committed": False}),
            encoding="utf-8",
        )
        unequal_path = temp / "unequal.json"
        unequal_path.write_text(
            json.dumps({"receipt_id": "receipt", "dry_run": False, "committed": True}),
            encoding="utf-8",
        )
        capabilities_path = temp / "capabilities.json"
        capabilities_path.write_text(json.dumps({
            "version": "0.10.0",
            "contract_identity": {"compatibility_epoch": 4},
            "product_entitlements": {"portfolio": False},
            "effective_capabilities": {"portfolio": True},
            "capability_access_modes": {"portfolio": "illustrative"},
            "tools": [
                {"name": "preview_tool", "available": True},
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")
        old_capabilities_path = temp / "old-capabilities.json"
        old_capabilities_path.write_text(json.dumps({
            "version": "0.9.9",
            "contract_identity": {"compatibility_epoch": 4},
            "product_entitlements": {"portfolio": False},
            "effective_capabilities": {"portfolio": True},
            "capability_access_modes": {"portfolio": "illustrative"},
            "tools": [
                {"name": "preview_tool", "available": True},
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")
        invalid_modes_path = temp / "invalid-modes.json"
        invalid_modes_path.write_text(json.dumps({
            "version": "0.10.0",
            "contract_identity": {"compatibility_epoch": 4},
            "product_entitlements": {"portfolio": False},
            "effective_capabilities": {"portfolio": True},
            "capability_access_modes": {"portfolio": "demo"},
            "tools": [
                {"name": "preview_tool", "available": True},
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")
        unavailable_mode_path = temp / "unavailable-mode.json"
        unavailable_mode_path.write_text(json.dumps({
            "tools": [
                {"name": "preview_tool", "available": False},
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")
        scope_gated_summary_path = temp / "scope-gated-summary.json"
        scope_gated_summary_path.write_text(json.dumps({
            "tools": [
                {
                    "name": "preview_tool",
                    "entitled": True,
                    "scoped": False,
                    "available": False,
                    "missing_oauth_scopes": ["portfolio:import"],
                },
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")
        scope_gated_full_path = temp / "scope-gated-full.json"
        scope_gated_full_path.write_text(json.dumps({
            "tools": [
                {
                    "name": "preview_tool",
                    "entitled": True,
                    "scoped": False,
                    "available": False,
                    "availability_reason": "oauth_scope_required",
                    "required_oauth_scopes": ["portfolio:import"],
                },
                {"name": "source_tool", "available": True},
            ],
        }), encoding="utf-8")

        def run(*args):
            return subprocess.run(
                [sys.executable, str(CONTRACT_CHECKER), *map(str, args)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

        passed = run(contract_path, "preview", pass_path)
        null = run(contract_path, "preview", null_path)
        unequal = run(contract_path, "preview", unequal_path)
        resolved = run("--resolve-args", contract_path, "preview", temp)
        connector_ready = run(
            "--validate-connector",
            contract_path,
            capabilities_path,
        )
        epoch_candidate_path = temp / "candidate-capabilities.json"
        candidate = json.loads(capabilities_path.read_text(encoding="utf-8"))
        candidate["contract_identity"]["compatibility_epoch"] = 5
        epoch_candidate_path.write_text(json.dumps(candidate), encoding="utf-8")
        connector_epoch5 = run("--validate-connector", contract_path, epoch_candidate_path)
        candidate["contract_identity"]["compatibility_epoch"] = 6
        epoch_candidate_path.write_text(json.dumps(candidate), encoding="utf-8")
        connector_epoch6 = run("--validate-connector", contract_path, epoch_candidate_path)
        connector_old = run(
            "--validate-connector",
            contract_path,
            old_capabilities_path,
        )
        connector_invalid_modes = run(
            "--validate-connector",
            contract_path,
            invalid_modes_path,
        )
        mode_ready = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            capabilities_path,
        )
        mode_unavailable = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            unavailable_mode_path,
        )
        mode_scope_summary = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            scope_gated_summary_path,
        )
        mode_scope_full = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            scope_gated_full_path,
        )
        check(
            passed.returncode == 0 and "PASS preview" in passed.stdout,
            "contract checker accepts matching values",
        )
        check(
            null.returncode == 1 and "null receipt_id" in null.stdout,
            "contract checker rejects null values",
        )
        check(
            unequal.returncode == 1 and "expected True" in unequal.stdout,
            "contract checker rejects unequal values",
        )
        check(
            resolved.returncode == 0
            and json.loads(resolved.stdout)["reconciliation_id"]
            == "11111111-1111-4111-8111-111111111111",
            "contract checker resolves chained probe arguments",
        )
        check(
            connector_ready.returncode == 0
            and "PASS connector" in connector_ready.stdout,
            "connector checker accepts the minimum compatible service",
        )
        check(
            connector_epoch5.returncode == 0 and connector_epoch6.returncode == 1,
            "connector checker accepts epoch 5 but rejects unknown future contracts",
        )
        check(
            connector_old.returncode == 1
            and "below required 0.10.0" in connector_old.stdout,
            "connector checker rejects an older service",
        )
        check(
            connector_invalid_modes.returncode == 1
            and "invalid capability_access_modes" in connector_invalid_modes.stdout,
            "connector checker rejects invalid capability access modes",
        )
        check(
            mode_ready.returncode == 0
            and "PASS mode test-skill.test-mode" in mode_ready.stdout
            and "capability-only check, 1 runtime probes unverified" in mode_ready.stdout,
            "mode checker labels capability-only checks without runtime probe responses",
        )
        check(
            mode_unavailable.returncode == 1
            and "missing required tools preview_tool" in mode_unavailable.stdout,
            "mode checker isolates an unavailable mode-scoped tool",
        )
        check(
            mode_scope_summary.returncode == 1
            and "missing OAuth scopes: portfolio:import — reconnect GradientCIO to grant"
            in mode_scope_summary.stdout
            and mode_scope_full.returncode == 1
            and "missing OAuth scopes: portfolio:import — reconnect GradientCIO to grant"
            in mode_scope_full.stdout,
            "mode checker surfaces missing OAuth scopes from summary missing_oauth_scopes or full oauth_scope_required rows",
        )
        (temp / "preview.json").write_text(
            json.dumps({"receipt_id": "receipt", "dry_run": True, "committed": False}),
            encoding="utf-8",
        )
        mode_runtime_ready = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            capabilities_path,
            temp,
        )
        check(
            mode_runtime_ready.returncode == 0
            and "1 runtime probes verified" in mode_runtime_ready.stdout,
            "mode checker verifies required runtime probes when response directory is supplied",
        )
        (temp / "preview.json").write_text(
            json.dumps({
                "error": {
                    "code": "backend_unavailable",
                    "http_status": 500,
                }
            }),
            encoding="utf-8",
        )
        mode_runtime_failed = run(
            "--validate-mode",
            contract_path,
            "test-skill",
            "test-mode",
            capabilities_path,
            temp,
        )
        check(
            mode_runtime_failed.returncode == 1
            and "failed required runtime probes" in mode_runtime_failed.stdout
            and "error backend_unavailable http 500" in mode_runtime_failed.stdout,
            "mode checker fails when a required runtime probe fails despite available tool capability",
        )
        live_provenance_path = temp / "live-strategy.json"
        live_provenance_path.write_text(
            json.dumps({
                "domain": "expected-statistics",
                "rows": [{"expected_return": 0.08, "expected_volatility": 0.12}],
                "cross_sectional_stats": {"grand_sharpe_ratio": 0.45},
                "provenance": {
                    "as_of": "2026-11-30",
                    "source_as_of": "2026-11-30",
                    "freshness": {
                        "status": "current",
                        "as_of": "2026-11-30",
                        "basis": "seed_pinned_fixture_clock",
                        "sources": [{
                            "reference": "gradient://strategy-lab/demo",
                            "as_of": "2026-11-30",
                        }],
                    },
                    "data_scope": {"kind": "live", "label": "Live"},
                },
                "validation": {"status": "passed"},
            }),
            encoding="utf-8",
        )
        live_provenance_check = run(
            CONTRACTS,
            "strategy_expected_statistics",
            live_provenance_path,
        )
        check(
            live_provenance_check.returncode == 1
            and "provenance.data_scope.kind expected 'illustrative', got 'live'"
            in live_provenance_check.stdout,
            "contract checker rejects Strategy Lab demo output mislabeled as live",
        )
