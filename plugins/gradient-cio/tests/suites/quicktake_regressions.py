"""Quick Take calculation and renderer regressions."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

from suites.harness import FIX, ROOT, check

RISK_PULSE_FIXTURE = FIX / "grip-risk-pulse-current.json"


def _run(
    skill_name: str,
    arguments: list[str],
) -> subprocess.CompletedProcess[str]:
    skill = ROOT / "skills" / skill_name
    return subprocess.run(
        [sys.executable, *arguments],
        cwd=skill,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _facts(
    skill_name: str,
    arguments: list[str],
) -> dict[str, object]:
    result = _run(skill_name, arguments)
    check(
        result.returncode == 0,
        f"{skill_name}: facts command succeeds"
        + (f" — {(result.stderr or result.stdout)[-300:]}" if result.returncode else ""),
    )
    if result.returncode != 0:
        return {}
    return json.loads(result.stdout)


def _check_png(path: pathlib.Path, expected_size: tuple[int, int], label: str) -> None:
    if not path.is_file():
        check(False, f"{label}: renderer creates the expected PNG")
        return
    with Image.open(path) as image:
        check(
            image.size == expected_size and image.mode in {"RGB", "RGBA"},
            f"{label}: PNG is {expected_size[0]}×{expected_size[1]}",
        )


def _spotlight_path_regressions() -> None:
    fixture = ROOT / "skills/gradient-tactical-dashboard/examples/rr_2026-10-21.json"
    with tempfile.TemporaryDirectory(prefix="gradient-spotlight-paths-") as directory:
        output = pathlib.Path(directory) / "render"
        for case, message, chart in (
            ("compact", "calendar-day gap", "one_year"),
            ("missing-high", "does not contain its reported high", "one_year"),
            ("compact-three-month", "selected.three_month_path has a", "three_month"),
        ):
            payload = json.loads(fixture.read_text(encoding="utf-8"))
            selected = payload["selected"]
            if case == "compact":
                # Match the connector's default compact sampling, including its endpoint.
                path = selected["one_year_path"]
                step = (len(path) - 1) // (52 - 1)
                selected["one_year_path"] = path[:-1:step][:51] + path[-1:]
            elif case == "missing-high":
                high_date = selected["one_year_range"]["high_date"]
                selected["one_year_path"] = [
                    point for point in selected["one_year_path"] if point["date"] != high_date
                ]
            else:
                path = selected["three_month_path"]
                step = (len(path) - 1) // (21 - 1)
                selected["three_month_path"] = path[:-1:step][:20] + path[-1:]
            input_path = output.parent / f"{case}.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = _run("gradient-signal-spotlight", [
                "scripts/render_spotlight.py", "--input", str(input_path),
                "--chart", chart, "--allow-stale", "--out", str(output),
                "--headline", "Relative returns diverge", "--explain", "A test of path coverage.",
            ])
            check(
                result.returncode != 0 and message in result.stderr and not output.exists(),
                f"Signal Spotlight rejects {case} evidence before rendering",
            )


def _risk_pulse_availability_regressions() -> None:
    skill = "gradient-risk-pulse"
    command = ["scripts/render_riskpulse.py", "--facts-only", "--allow-stale", "--input"]
    current = _facts(skill, [*command, str(RISK_PULSE_FIXTURE)])
    check(
        current.get("availability") == "current"
        and current.get("score") == 72
        and current.get("one_week_ago") == {"date": "2026-10-14", "score": 76, "change": -4}
        and current.get("four_weeks_ago") == {"date": "2026-09-23", "score": 62, "change": 10},
        "Risk Pulse accepts current GRIP and preserves point changes",
    )

    with tempfile.TemporaryDirectory(prefix="gradient-risk-pulse-") as directory:
        fixture_path = pathlib.Path(directory) / "grip.json"
        grip = json.loads(RISK_PULSE_FIXTURE.read_text(encoding="utf-8"))
        grip["availability"]["status"] = "available"
        fixture_path.write_text(json.dumps(grip), encoding="utf-8")
        legacy = _facts(skill, [*command, str(fixture_path)])
        check(
            legacy.get("availability") == "available" and legacy.get("score") == 72,
            "Risk Pulse accepts legacy available GRIP without changing its reported status",
        )

        for status in ("last_known_good", "unavailable", "unknown", None):
            if status is None:
                del grip["availability"]["status"]
            else:
                grip["availability"]["status"] = status
            fixture_path.write_text(json.dumps(grip), encoding="utf-8")
            result = _run(skill, [*command, str(fixture_path)])
            check(
                result.returncode != 0 and f"GRIP availability is {status!r}" in result.stderr,
                f"Risk Pulse rejects GRIP availability {status!r}",
            )

        grip["availability"]["status"] = "current"
        grip["current"]["calibrationDiagnostics"]["saturationGate"]["status"] = "failed"
        fixture_path.write_text(json.dumps(grip), encoding="utf-8")
        failed = _run(skill, [*command, str(fixture_path), "--allow-saturated"])
        check(
            failed.returncode != 0 and "calibration saturation gate failed" in failed.stderr,
            "Risk Pulse rejects failed calibration even with the pinned-history override",
        )


def quicktake_regressions() -> None:
    print("Quick Take checks")
    lens = _facts(
        "gradient-portfolio-lens",
        [
            "scripts/pa_viz.py",
            "facts",
            "--spec",
            "examples/post_capital_vs_risk.json",
        ],
    )
    lens_base = lens.get("base", {}) if isinstance(lens, dict) else {}
    lens_classes = (
        lens_base.get("classes", []) if isinstance(lens_base, dict) else []
    )
    check(
        lens.get("format") == "capital_vs_risk"
        and abs(float(lens_base.get("vol", 0)) - 0.0902760655616782) < 1e-12
        and len(lens_classes) > 0
        and abs(float(lens_classes[0].get("risk_share", 0)) - 0.550921319522601)
        < 1e-12,
        "Portfolio Lens preserves expected volatility and Euler risk share",
    )

    spotlight = _facts(
        "gradient-signal-spotlight",
        [
            "scripts/render_spotlight.py",
            "--input",
            "../gradient-tactical-dashboard/examples/rr_2026-10-21.json",
            "--facts-only",
            "--allow-stale",
        ],
    )
    check(
        spotlight.get("pair_id") == "china_vs_india"
        and spotlight.get("move_pct") == -9.17
        and spotlight.get("percentile_abs") == 98
        and spotlight.get("one_year_range", {}).get("high_pct") == 13.97
        and spotlight.get("one_year_range", {}).get("low_pct") == -34.17,
        "Signal Spotlight accepts the full path and preserves its reported move and extrema",
    )
    _spotlight_path_regressions()

    risk = _facts(
        "gradient-risk-pulse",
        [
            "scripts/render_riskpulse.py",
            "--input",
            "../gradient-tactical-dashboard/examples/grip_2026-10-21.json",
            "--facts-only",
            "--allow-stale",
        ],
    )
    pillars = risk.get("pillars", []) if isinstance(risk, dict) else []
    check(
        risk.get("availability") == "degraded"
        and risk.get("availability_reasons") == ["lagging_contributors"]
        and risk.get("lagging_series") == ["GEBP"]
        and risk.get("score") == 72
        and risk.get("stance") == "Defensive"
        and len(pillars) == 5
        and pillars[3].get("score") == 87,
        "Risk Pulse preserves lagging inputs, GRIP score, stance and pillars when degraded",
    )
    _risk_pulse_availability_regressions()

    dashboard = _facts(
        "gradient-tactical-dashboard",
        [
            "scripts/render_dashboard.py",
            "--spec",
            "examples/dashboard_2026-10-21.json",
            "--facts-only",
        ],
    )
    dashboard_values = dashboard.get("values", [])
    check(
        dashboard.get("inputs", {}).get("rr", {}).get("validation_status")
        == "passed"
        and not any("error" in row for row in dashboard_values)
        and any(row.get("display") == "−2.1 pp" for row in dashboard_values),
        "Tactical Dashboard resolves validated inputs and CMA edges",
    )

    ask = _facts(
        "gradient-ask-gradient",
        [
            "scripts/render_ask.py",
            "--spec",
            "examples/ask_value_growth_2026-10-21.json",
            "--facts-only",
        ],
    )
    ask_displays = {row.get("display") for row in ask.get("values", [])}
    check(
        {"6.3%", "4.2%", "−9.6%", "+2.1 pp"} <= ask_displays,
        "Ask Gradient preserves expected-return, signal and spread values",
    )

    with tempfile.TemporaryDirectory(prefix="gradient-quicktakes-") as directory:
        output = pathlib.Path(directory)
        dashboard_example = (
            ROOT
            / "skills"
            / "gradient-tactical-dashboard"
            / "examples"
            / "dashboard_2026-10-21.json"
        )
        adaptive_dashboard = json.loads(
            dashboard_example.read_text(encoding="utf-8")
        )
        adaptive_dashboard["inputs"] = {
            name: str((dashboard_example.parent / source).resolve())
            for name, source in adaptive_dashboard["inputs"].items()
        }
        adaptive_dashboard["explain_square"] = (
            adaptive_dashboard["explain"]
            + " The complete committee analysis remains on the square canvas "
            "while the scorecard bands adapt to measured Inter font metrics."
        )
        adaptive_spec = output / "dashboard-adaptive.json"
        adaptive_spec.write_text(
            json.dumps(adaptive_dashboard),
            encoding="utf-8",
        )
        render_cases = (
            (
                "gradient-portfolio-lens",
                [
                    "scripts/pa_viz.py",
                    "render",
                    "--spec",
                    "examples/post_capital_vs_risk.json",
                    "--sizes",
                    "square",
                    "--out",
                    str(output / "lens"),
                ],
                output / "lens" / "pa_total_plan_capital_vs_risk_square.png",
            ),
            (
                "gradient-signal-spotlight",
                [
                    "scripts/render_spotlight.py",
                    "--input",
                    "../gradient-tactical-dashboard/examples/rr_2026-10-21.json",
                    "--allow-stale",
                    "--brand",
                    "gradient",
                    "--sizes",
                    "square",
                    "--out",
                    str(output / "spotlight"),
                    "--headline",
                    "China trails India in the latest relative-return signal",
                    "--subtitle",
                    "Falling line = China Equity trailing India Equity",
                    "--explain",
                    "Gradient flags a sharp relative move. Our read: this is evidence of divergence, not a forecast.",
                ],
                output
                / "spotlight"
                / "spotlight_china_vs_india_2026-10-21_square.png",
            ),
            (
                "gradient-risk-pulse",
                [
                    "scripts/render_riskpulse.py",
                    "--input",
                    str(RISK_PULSE_FIXTURE),
                    "--allow-stale",
                    "--brand",
                    "gradient",
                    "--sizes",
                    "square",
                    "--out",
                    str(output / "risk"),
                    "--headline",
                    "Risk pressure eased, but GRIP remains Defensive",
                    "--subtitle",
                    "0-100 scale: higher = more risk pressure",
                    "--explain",
                    "Rates remain the strongest source of pressure while credit is calmer. Our read: pressure remains elevated but uneven.",
                ],
                output / "risk" / "riskpulse_2026-10-21_square.png",
            ),
            (
                "gradient-tactical-dashboard",
                [
                    "scripts/render_dashboard.py",
                    "--spec",
                    "examples/dashboard_2026-10-21.json",
                    "--sizes",
                    "square",
                    "--brand",
                    "gradient",
                    "--out",
                    str(output / "dashboard"),
                ],
                output / "dashboard" / "dashboard_2026-10-21_square.png",
            ),
            (
                "gradient-tactical-dashboard",
                [
                    "scripts/render_dashboard.py",
                    "--spec",
                    str(adaptive_spec),
                    "--sizes",
                    "square",
                    "--brand",
                    "gradient",
                    "--out",
                    str(output / "dashboard-adaptive"),
                ],
                output
                / "dashboard-adaptive"
                / "dashboard_2026-10-21_square.png",
            ),
            (
                "gradient-ask-gradient",
                [
                    "scripts/render_ask.py",
                    "--spec",
                    "examples/ask_value_growth_2026-10-21.json",
                    "--sizes",
                    "square",
                    "--brand",
                    "gradient",
                    "--out",
                    str(output / "ask"),
                ],
                output / "ask" / "ask_value_vs_growth_2026-10-21_square.png",
            ),
        )
        for skill_name, arguments, png in render_cases:
            result = _run(skill_name, arguments)
            check(
                result.returncode == 0,
                f"{skill_name}: representative canvas renders"
                + (
                    f" — {(result.stderr or result.stdout)[-300:]}"
                    if result.returncode
                    else ""
                ),
            )
            _check_png(png, (1080, 1080), skill_name)
