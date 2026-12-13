#!/usr/bin/env python3
"""Project historical standard-period rows to report-safe evidence."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


_COVERAGE_FIELDS = (
    "period", "label", "coverage_status", "missing_reason",
    "month_count", "required_months", "start_date", "end_date",
)
_COMPARISON_FIELDS = ("policy_benchmark_return", "arithmetic_excess_return")


def project_standard_periods(value: object) -> list[dict[str, Any]] | None:
    """Keep results only for explicitly available rows; never use section status."""
    if value is None:
        return None
    if not isinstance(value, list):
        raise ValueError("standard_periods must be an array or null")
    projected: list[dict[str, Any]] = []
    for index, row in enumerate(value):
        if not isinstance(row, dict) or not isinstance(row.get("period"), str) or not row["period"].strip():
            raise ValueError(f"standard_periods[{index}] must have a period")
        status = row.get("coverage_status")
        if status == "available":
            safe = dict(row)
            if row.get("policy_benchmark_coverage_status") != "available":
                for field in _COMPARISON_FIELDS:
                    if safe.get(field) is not None:
                        safe.pop(field)
            projected.append(safe)
            continue
        safe = {field: row[field] for field in _COVERAGE_FIELDS if field in row}
        if not isinstance(status, str) or not status.strip():
            safe["coverage_status"] = "unavailable"
        reason = row.get("missing_reason")
        if not ((isinstance(reason, str) and reason.strip()) or (isinstance(reason, dict) and reason)):
            safe["missing_reason"] = "The source did not return available coverage or a missing reason for this period."
        projected.append(safe)
    return projected


def validate_standard_period_evidence(meta: dict[str, Any]) -> list[str]:
    """Check optional, explicitly sourced report evidence before PDF or slide rendering."""
    key = "standard_periods_by_source"
    if key not in meta:
        return []
    evidence = meta[key]
    if not isinstance(evidence, dict):
        return [f"meta.{key} must map source tags to projected standard-period rows"]
    errors: list[str] = []
    for tag, rows in evidence.items():
        path = f"meta.{key}.{tag}"
        if not re.fullmatch(r"S[1-9][0-9]*", tag):
            errors.append(f"{path} must use a source tag such as S1")
        try:
            clean = project_standard_periods(rows)
        except ValueError as error:
            errors.append(f"{path}: {error}")
            continue
        if rows != clean:
            differing = ", ".join(
                row["period"] for row, safe in zip(rows, clean or []) if row != safe
            )
            errors.append(
                f"{path} has unguarded standard-period evidence ({differing}); "
                "run shared/standard_periods.py and use its projected rows"
            )
    return errors


def main() -> int:
    """Read the saved connector payload and emit only guarded rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="saved get_portfolio_historical_returns data JSON")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if not isinstance(payload, dict) or "standard_periods" not in payload:
            raise ValueError("expected the connector data object containing standard_periods")
        rows = project_standard_periods(payload["standard_periods"])
    except (OSError, ValueError) as error:
        parser.exit(1, f"Standard-period evidence: {error}\n")
    print(json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
