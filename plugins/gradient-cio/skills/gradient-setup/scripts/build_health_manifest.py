#!/usr/bin/env python3
"""Build a one-call-per-read-tool health manifest without invoking mutations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from check_contract import probe_access_blocker

MUTATING_TOOLS = frozenset(
    {
        "commit_portfolio_import",
        "confirm_portfolio_import_mappings",
        "preview_portfolio_import",
        "resolve_portfolio_import_entities",
        "rollback_portfolio_import_bundle",
        "save_strategy_lab_scenario",
        "stage_portfolio_import_records",
        "stage_private_market_holding_records",
        "start_portfolio_import_session",
    }
)


def _read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def build_manifest(
    contracts: dict[str, Any],
    public_tools: dict[str, Any],
    capabilities: dict[str, Any],
) -> dict[str, Any]:
    """Return bounded calls and explicit skips for every plugin tool."""
    probes = contracts.get("probes")
    tool_names = public_tools.get("tools")
    capability_rows = capabilities.get("tools")
    if not isinstance(probes, list) or not isinstance(tool_names, list):
        raise ValueError("contracts probes and public tool catalog are required")
    if not isinstance(capability_rows, list):
        capability_rows = []
    capability_by_tool = {
        str(row.get("name")): row
        for row in capability_rows
        if isinstance(row, dict) and isinstance(row.get("name"), str)
    }
    probe_by_tool: dict[str, dict[str, Any]] = {}
    workspace_probe_ids: set[str] = set()
    workspace_blockers: dict[str, str] = {}
    example_only_tools: set[str] = set()
    for probe in probes:
        if not isinstance(probe, dict):
            continue
        tool = probe.get("tool")
        if isinstance(tool, str) and probe.get("set") == "public-market-portfolios":
            example_only_tools.add(tool)
        if probe.get("required_capabilities"):
            workspace_probe_ids.add(probe["id"])
        if (
            isinstance(tool, str)
            and tool not in MUTATING_TOOLS
            and probe.get("set") in {"standard", "full"}
            and tool not in probe_by_tool
        ):
            blocker = probe_access_blocker(probe, capabilities)
            if blocker:
                workspace_blockers.setdefault(tool, blocker)
            else:
                probe_by_tool[tool] = probe

    selected_probes = {probe["id"] for probe in probe_by_tool.values()}
    calls: list[dict[str, Any]] = []
    skips: list[dict[str, str]] = []
    for tool in sorted(str(name) for name in tool_names):
        if tool in MUTATING_TOOLS:
            skips.append({"tool": tool, "reason": "mutation_not_run"})
            continue
        capability = capability_by_tool.get(tool)
        if capability is not None and capability.get("available") is not True:
            skips.append(
                {
                    "tool": tool,
                    "reason": str(
                        capability.get("availability_reason")
                        or "tool_not_available"
                    ),
                }
            )
            continue
        probe = probe_by_tool.get(tool)
        if probe is None:
            reason = (
                "optional_example_probe_only" if tool in example_only_tools
                else workspace_blockers.get(tool, "safe_fixture_not_declared")
            )
            skips.append({"tool": tool, "reason": reason})
            continue
        dependencies = probe.get("depends_on", [])
        if (set(dependencies) & workspace_probe_ids) - selected_probes:
            skips.append({"tool": tool, "reason": "workspace_probe_dependency_not_run"})
            continue
        calls.append(
            {
                "tool": tool,
                "probe_id": str(probe["id"]),
                "args": probe.get("args", {}),
                "depends_on": dependencies,
            }
        )
    return {
        "mode": "read_only_one_call_per_tool",
        "calls": calls,
        "skips": skips,
        "counts": {
            "catalog_tools": len(tool_names),
            "calls": len(calls),
            "skips": len(skips),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contracts", type=Path)
    parser.add_argument("public_tools", type=Path)
    parser.add_argument("capabilities", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    manifest = build_manifest(
        _read_object(args.contracts),
        _read_object(args.public_tools),
        _read_object(args.capabilities),
    )
    rendered = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if args.out is None:
        print(rendered, end="")
    else:
        args.out.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
