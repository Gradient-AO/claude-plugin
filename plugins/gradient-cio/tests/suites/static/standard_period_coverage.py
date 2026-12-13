"""Verify short return histories cannot supply full-period figures."""

import json
import subprocess
import sys

from suites.harness import FIX, ROOT, check
from report_layout import LayoutPolicyError, prepare_report_for_render


def standard_period_coverage_checks() -> None:
    fixture = FIX / "standard-period-coverage.json"
    original = json.loads(fixture.read_text(encoding="utf-8"))["standard_periods"]
    result = subprocess.run(
        [sys.executable, str(ROOT / "shared/standard_periods.py"), str(fixture)],
        capture_output=True, text=True, encoding="utf-8", check=False,
    )
    check(result.returncode == 0, "standard-period evidence projection runs")
    if result.returncode:
        return
    available, partial, missing_status, no_benchmark = rows = json.loads(result.stdout)
    check(
        available == original[0]
        and partial == {
            key: original[1][key]
            for key in ("period", "label", "coverage_status", "month_count", "required_months", "missing_reason")
        }
        and missing_status["coverage_status"] == "unavailable"
        and "source did not return" in missing_status["missing_reason"]
        and "annualized_return" not in missing_status
        and no_benchmark["total_return"] == 0.024
        and no_benchmark["policy_benchmark_missing_reason"] == {"code": "insufficient_overlap"}
        and "policy_benchmark_return" not in no_benchmark
        and "arithmetic_excess_return" not in no_benchmark,
        "row coverage hides partial and unverified figures without losing governed values or reasons",
    )

    for filename in (
        "portfolio.json", "portfolio-comprehensive.json", "ic-memo.json",
        "portfolio-attribution-report.json", "attribution-compare-fallback.json",
        "construction-fixed-income.json", "construction-global-public-equity.json",
        "construction-marketable-alternatives.json", "construction-private-markets.json",
        "construction-real-assets.json",
    ):
        report = json.loads((FIX / filename).read_text(encoding="utf-8"))
        report["meta"]["standard_periods_by_source"] = {"S1": rows}
        prepared = prepare_report_for_render(report)
        report["meta"]["standard_periods_by_source"]["S1"] = original
        try:
            prepare_report_for_render(report)
        except LayoutPolicyError as error:
            result_text = str(error)
        else:
            result_text = ""
        check(
            prepared["meta"]["standard_periods_by_source"]["S1"] == rows
            and "unguarded standard-period evidence (trailing_1y, trailing_3y, itd)" in result_text,
            f"{filename}: shared render preflight accepts guarded rows and rejects raw partial figures",
        )
