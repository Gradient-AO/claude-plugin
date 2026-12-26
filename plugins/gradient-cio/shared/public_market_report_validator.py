#!/usr/bin/env python3
"""Validate both Public Market Portfolio report formats before rendering."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from report_constants import ILLUSTRATIVE_LABEL
from report_json_validator import (
    SOURCES_APPENDIX_TITLE,
    JsonValue,
    ReportSpec,
    SectionRule,
    as_object,
    load_json,
    section_objects,
    section_text,
    validate_report,
)
from report_vocab import REVIEW_VOCAB

DISCLOSURE = "Research only — hypothetical; not trade instructions or a tax estimate"
REPORTS = {
    "review": (
        "Executive Portfolio Assessment",
        "Holdings and Exposure",
        "Filing Changes and Digest",
        "Benchmark Replay",
        "Modeled Return and Drawdown",
        "Signal Fit",
        "Follow-ups",
    ),
    "policy": (
        "Executive Policy Assessment",
        "Saved Terms and Compliance",
        "Policy Statement and Approval History",
        "Model Comparison",
        "Hypothetical Rebalance",
        "Follow-ups",
    ),
}
ANALYTICAL = {
    "review": ("Holdings and Exposure", "Benchmark Replay", "Modeled Return and Drawdown", "Signal Fit"),
    "policy": ("Saved Terms and Compliance", "Model Comparison", "Hypothetical Rebalance"),
}


def validate(document: JsonValue, expected_mode: str) -> list[str]:
    root = as_object(document) or {}
    meta = as_object(root.get("meta")) or {}
    mode = meta.get("mode")
    if not isinstance(mode, str) or mode not in REPORTS or mode != expected_mode:
        return ["meta.mode must match the requested Public Market Portfolio report (review or policy)"]
    titles = (*REPORTS[mode], SOURCES_APPENDIX_TITLE)
    analytical_patterns = tuple(map(re.escape, ANALYTICAL[mode]))
    spec = ReportSpec(
        name=f"Public Market Portfolio {mode}",
        section_rules=tuple(SectionRule(re.escape(title), title) for title in titles),
        appendix_pattern=re.escape(SOURCES_APPENDIX_TITLE),
        signal_levels=REVIEW_VOCAB.signal_levels | {"partial"},
        completeness_states=REVIEW_VOCAB.completeness_states,
        illustrative_label=ILLUSTRATIVE_LABEL,
        analysis_section_patterns=analytical_patterns,
        analytical_section_patterns=analytical_patterns,
        require_visual_before_first_table=True,
    )
    errors = validate_report(document, spec)
    sections = {
        str(section["title"]): section
        for section in section_objects(root)
        if isinstance(section.get("title"), str)
    }
    if meta.get("data_scope_banner") == ILLUSTRATIVE_LABEL:
        executive = sections.get(REPORTS[mode][0], {})
        if ILLUSTRATIVE_LABEL not in section_text(executive):
            errors.append("The executive section must carry the standard illustrative label")
    for title, text in (
        (("Executive Policy Assessment", DISCLOSURE), ("Hypothetical Rebalance", DISCLOSURE))
        if mode == "policy"
        else (("Benchmark Replay", "not realized performance"), ("Modeled Return and Drawdown", "issuer-specific risk excluded"))
    ):
        if text.casefold() not in section_text(sections.get(title, {})).casefold():
            errors.append(f"{title} must disclose: {text}")
    return errors


def main(argv: list[str], expected_mode: str) -> int:
    if len(argv) != 2:
        print(f"Usage: {Path(argv[0]).name} <report.json>")
        return 2
    document, error = load_json(Path(argv[1]))
    if error is not None:
        print(f"ERROR — {error}")
        return 2
    errors = validate(document, expected_mode)
    if errors:
        print("FAIL — " + "\n  - ".join(errors))
        return 1
    print("PASS — Public Market Portfolio report")
    return 0
