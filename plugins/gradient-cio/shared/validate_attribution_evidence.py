#!/usr/bin/env python3
"""Check original historical attribution evidence before it enters a report."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


PORTFOLIO_RECONCILIATION_TOLERANCE = 0.0025
PORTFOLIO_GAP = "portfolio_attribution_minus_entity_return"
PORTFOLIO_CHECK = "portfolio_attribution_entity_return_reconciliation"


def _fraction(value: object) -> float | None:
    if type(value) not in (float, int):
        return None
    try:
        fraction = float(value)
    except OverflowError:
        return None
    return fraction if math.isfinite(fraction) else None


def _display_return(value: object) -> str:
    fraction = _fraction(value)
    return "Not available" if fraction is None else f"{fraction:.2%}"


def _failure_receipt(error: dict) -> dict | None:
    """Find the public check receipt in the connector or direct backend error."""
    details = error.get("details")
    checks = error.get("failed_checks")
    if not isinstance(checks, list) and isinstance(details, dict):
        checks = details.get("failed_checks")
    if isinstance(checks, list):
        for check in checks:
            if isinstance(check, dict) and (
                check.get("id") == PORTFOLIO_CHECK
                or check.get("path") == f"$.diagnostics.entity_return_reconciliation.{PORTFOLIO_GAP}"
            ):
                observed = check.get("observed")
                return observed if isinstance(observed, dict) else {PORTFOLIO_GAP: observed}
    ids = error.get("failed_check_ids")
    return {} if isinstance(ids, list) and PORTFOLIO_CHECK in ids else None


def _mismatch_finding(receipt: dict, gap: float | None) -> str:
    attributed = _display_return(receipt.get("attributed_portfolio_return"))
    entity = _display_return(receipt.get("portfolio_entity_return"))
    returned_gap = f" (returned gap {gap * 10_000:+.1f} bp)" if gap is not None else ""
    return (
        f"Attribution does not reconcile: attributed portfolio return {attributed}; "
        f"stored entity return {entity}{returned_gap}. "
        "Withhold attribution excess and effects for this scope and window."
    )


def evidence_error(payload: object) -> str | None:
    """Return a blocking finding, using the server's signed gap and returns."""
    error = payload.get("error") if isinstance(payload, dict) else None
    if isinstance(error, dict):
        receipt = _failure_receipt(error)
        if receipt is not None:
            return _mismatch_finding(receipt, _fraction(receipt.get(PORTFOLIO_GAP)))
        return "The attribution tool returned an error; no historical effects can be used."
    data = payload.get("data", payload) if isinstance(payload, dict) else None
    diagnostics = data.get("diagnostics") if isinstance(data, dict) else None
    receipt = diagnostics.get("entity_return_reconciliation") if isinstance(diagnostics, dict) else None
    if not isinstance(receipt, dict) or PORTFOLIO_GAP not in receipt:
        return "Attribution reconciliation was not returned; request the diagnostics section."
    raw_gap = receipt[PORTFOLIO_GAP]
    if raw_gap is None:
        return None  # The server documented unavailable reconciliation; preserve that limitation.
    gap = _fraction(raw_gap)
    if gap is None:
        return "Attribution reconciliation has an invalid portfolio return gap."
    if abs(gap) <= PORTFOLIO_RECONCILIATION_TOLERANCE:
        return None
    return _mismatch_finding(receipt, gap)


def _file_error(path: Path) -> str | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(payload, list) and len(payload) == 1 and isinstance(payload[0], dict):
            payload = json.loads(payload[0]["text"]) if isinstance(payload[0].get("text"), str) else payload
        return evidence_error(payload)
    except (OSError, ValueError):
        return "Could not read the original attribution response as JSON."


def _check_files(paths: list[Path]) -> bool:
    passed = True
    for path in paths:
        error = _file_error(path)
        if error is not None:
            print(f"FAIL — {path.name}: {error}", file=sys.stderr)
            passed = False
    return passed


def report_cli_args(argv: list[str]) -> tuple[Path | None, int]:
    """Check optional original evidence before checking the authored report."""
    parser = argparse.ArgumentParser(prog=Path(argv[0]).name)
    parser.add_argument("report", type=Path)
    parser.add_argument("--attribution-evidence", type=Path, action="append", default=[])
    args = parser.parse_args(argv[1:])
    if not _check_files(args.attribution_evidence):
        return None, 1
    return args.report, 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path, nargs="+")
    args = parser.parse_args()
    if not _check_files(args.response):
        return 1
    print("PASS — no blocking portfolio-side attribution gap in the supplied diagnostics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
