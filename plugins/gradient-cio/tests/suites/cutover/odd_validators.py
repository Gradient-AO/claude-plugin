"""Fixture-backed ODD and DDQ validator contract checks."""

import json
import re
import subprocess
import sys
import tempfile
from copy import deepcopy
from functools import partial
from pathlib import Path

from suites.harness import ANALYTICAL_REPORT_VALIDATORS, check


RECOMMENDATIONS = ("hire", "fire", "terminate", "redeem from", "allocate to")


def _check_cli(validator, label, arguments, code, message):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(validator), *map(str, arguments)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    ok = result.returncode == code and message in result.stdout
    details = f"; exit {result.returncode}:\n{result.stdout}{result.stderr}" if not ok else ""
    check(ok, f"{label}{details}" if ok else f"{label} (expected exit {code}; {message}){details}")


def _check_report(validator, path, suite, label, report, error=None):
    path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
    label = f"{suite}: {label}"
    if error is None:
        _check_cli(validator, label, [path], 0, "JSON contract is valid.")
    else:
        _check_cli(validator, label, [path], 1, f"  - {error}")


def _blocks(report, title):
    return next(
        section["blocks"] for section in report["sections"] if section["title"] == title
    )


def _block(blocks, kind):
    return next(block for block in blocks if block["type"] == kind)


def _without_source(text):
    return re.sub(r"\s*\[S\d+\]", "", text)


def _check_prohibited_language(validate, fixture, phrases):
    for phrase in phrases:
        report = deepcopy(fixture)
        report["executive"]["bottom_line"] += f" The proposed action is to {phrase}."
        validate(f"rejects '{phrase}'", report, f"Prohibited report language: '{phrase}'")


def _odd_full_checks(validate, fixture):
    id_error = "full-report section IDs must be exactly:"
    report = deepcopy(fixture)
    report["sections"][1]["id"] = "firm-profile"
    validate("rejects a wrong section ID", report, id_error)

    report = deepcopy(fixture)
    profile, regulatory = report["sections"][1:3]
    profile["id"], regulatory["id"] = regulatory["id"], profile["id"]
    validate("rejects reordered section IDs with unchanged titles", report, id_error)

    for key, value in (("new_page", True), ("page_break", "force")):
        report = deepcopy(fixture)
        report["sections"][1][key] = value
        validate(
            f"rejects {key}={value!r}",
            report,
            "Firm profile & ownership must not force a page break",
        )

    profile_title = "Firm profile & ownership"
    for location in ("top-level", "left", "right"):
        report = deepcopy(fixture)
        blocks = _blocks(report, profile_title)
        block = (
            _block(blocks, "tiles")
            if location == "top-level"
            else _block(blocks, "two_col")[location][0]
        )
        block["title"] = "Visual evidence"
        validate(
            f"rejects generic Visual evidence in {location}",
            report,
            f"{profile_title} uses forbidden generic Visual evidence placeholder",
        )

    for missing in ("Form ADV", "[S1]"):
        report = deepcopy(fixture)
        stacked = _block(_block(_blocks(report, profile_title), "two_col")["right"], "stacked")
        stacked["note"] = stacked["note"].replace(missing, "")
        validate(
            f"rejects a stacked profile visual without {missing}",
            report,
            "Firm profile stacked visuals must identify Form ADV support and include an [S#] source tag",
        )

    _check_prohibited_language(validate, fixture, RECOMMENDATIONS)

    report = deepcopy(fixture)
    questions = _blocks(report, "Follow-up questions & open items")
    questions[:] = [
        {
            "type": "questions",
            "items": [
                {
                    "q": "Can you confirm the employee count?",
                    "why": "The filing sets the baseline [S1].",
                }
            ],
        }
    ]
    validate("accepts sourced follow-up questions", report)
    item = questions[0]["items"][0]
    item["why"] = _without_source(item["why"])
    validate("rejects an unsourced follow-up question", report, "Question 1 why must contain an [S#] tag")

    report = deepcopy(fixture)
    report["executive"]["tiles"][0]["label"] = "Firm size"
    validate(
        "rejects a wrong executive tile label",
        report,
        "executive tile labels must be, in order: Regulatory AUM, Private funds, Item 11, Composite",
    )
    report = deepcopy(fixture)
    tile = report["executive"]["tiles"][0]
    tile["sub"] = _without_source(tile["sub"])
    validate(
        "rejects an unsourced executive tile",
        report,
        "executive tile 'Regulatory AUM' must cite an [S#]",
    )


def _odd_compare_checks(validate, fixture):
    _check_prohibited_language(
        validate, fixture, ("best manager", "preferred adviser", "top-tier firm", "allocate to")
    )

    report = deepcopy(fixture)
    blocks = _blocks(report, "Side-by-side comparison")
    blocks.remove(_block(blocks, "bars"))
    validate(
        "rejects two comparison bar visuals",
        report,
        'Section "Side-by-side comparison" is missing RAUM, clients and disclosure bars',
    )
    report = deepcopy(fixture)
    blocks = _blocks(report, "Form 13F overlap")
    blocks.remove(_block(blocks, "heat"))
    validate(
        "rejects a missing overlap heat matrix",
        report,
        'Section "Form 13F overlap" is missing overlap heat matrix',
    )
    report = deepcopy(fixture)
    columns = _block(_blocks(report, "Coverage and next steps"), "two_col")
    row = _block(columns["right"], "table")["rows"][0]
    row[-1] = _without_source(row[-1])
    validate(
        "rejects an unsourced next step",
        report,
        "Coverage and next steps action row 1 must contain an [S#] tag",
    )


def _ddq_fixed_sections(validate, fixture):
    for index, (section_id, title) in enumerate((
        ("executive", "Executive summary"),
        ("discrepancies-follow-ups", "Discrepancies and follow-ups"),
        ("firm-reconciliation", "Firm reconciliation"),
    )):
        for field in ("id", "title"):
            report = deepcopy(fixture)
            report["sections"][index][field] = "incorrect"
            validate(
                f"rejects wrong section {index + 1} {field}",
                report,
                f"Section {index + 1} must use id '{section_id}' and title '{title}'",
            )

    for index, title, section_id in (
        (4, "Coverage and scope", "coverage-scope"),
        (5, "Appendix — Sources and methods", "sources-method"),
    ):
        report = deepcopy(fixture)
        report["sections"][index]["id"] = "incorrect"
        validate(f"rejects a wrong {section_id} ID", report, f"{title} must use id '{section_id}'")

    for label in ("empty coverage", "non-singleton coverage", "non-two_col coverage"):
        report = deepcopy(fixture)
        blocks = _blocks(report, "Coverage and scope")
        text = {"type": "text", "text": "Scope note."}
        if label == "empty coverage":
            blocks.clear()
        elif label == "non-singleton coverage":
            blocks.append(text)
        else:
            blocks[:] = [text]
        validate(f"rejects {label}", report, "Coverage and scope must be one two_col block")


def _fund_rows(section, count):
    table = _block(section["blocks"], "table")
    table["rows"] = [deepcopy(table["rows"][i % len(table["rows"])]) for i in range(count)]


def _split_funds(fixture, *row_counts):
    report = deepcopy(fixture)
    sections = report["sections"]
    fund = sections[3]
    split = []
    for index, count in enumerate(row_counts, start=1):
        section = deepcopy(fund)
        section["title"] = f"Fund reconciliation — Example Fund {index} (TEST)"
        if index > 1:
            section["id"] = f"fund-reconciliation-example-{index}"
        _fund_rows(section, count)
        split.append(section)
    sections[3:4] = split
    return report


def _ddq_fund_threshold(validate, fixture):
    report = deepcopy(fixture)
    _fund_rows(report["sections"][3], 24)
    validate("accepts a compact fund section at exactly 24 rows", report)
    validate("accepts a 24-row fund section in a split report", _split_funds(fixture, 24, 1))
    for counts in ((12, 12), (1, 1)):
        validate(
            f"rejects split fund sections with {sum(counts)} rows total",
            _split_funds(fixture, *counts),
            "Fund tables totaling 24 rows or fewer must use one "
            "'fund-reconciliation' / 'Fund reconciliation' section",
        )
    validate(
        "rejects a split fund section with 25 rows",
        _split_funds(fixture, 25, 1),
        "Fund reconciliation — Example Fund 1 (TEST) exceeds 24 body rows",
    )
    for label, index, section_id in (
        ("a wrong first split ID", 3, "fund-reconciliation-first"),
        ("a wrong subsequent split ID prefix", 4, "example-2"),
        ("duplicate split IDs", 5, "fund-reconciliation-example-2"),
    ):
        report = _split_funds(fixture, 12, 12, 1)
        report["sections"][index]["id"] = section_id
        validate(f"rejects {label}", report, "Per-fund reconciliation sections need unique stable fund IDs")


def _ddq_lead_flow(validate, fixture):
    # The original fund Analysis title contains "unavailable". An available
    # baseline is needed to exercise the required-table branch.
    available = deepcopy(fixture)
    _blocks(available, "Fund reconciliation")[1]["title"] = "Analysis — Canonical fund ID unresolved"
    validate("accepts firm and fund evidence-led layouts", available)
    for title in ("Firm reconciliation", "Fund reconciliation"):
        report = deepcopy(available)
        blocks = _blocks(report, title)
        heat, analysis, table = blocks
        neutral = {"type": "callout", "tone": "watch", "text": "Coverage is partial [S1]."}
        unavailable = {**neutral, "text": "Not available — no matching evidence was returned [S1]."}
        for label, replacement, error in (
            ("accepts a typed-unavailability lead without a heat or table", [unavailable, analysis], None),
            ("rejects empty blocks", [], "must contain report blocks"),
            (
                "rejects a non-heat lead without typed unavailability",
                [neutral, analysis, table],
                "must lead with heat or typed unavailability",
            ),
            ("rejects missing Analysis", [heat, table], "must include sourced Analysis before tables"),
            ("rejects late Analysis", [heat, table, analysis], "must place Analysis before supporting tables"),
            ("rejects a missing supporting table", [heat, analysis], "must include a supporting table"),
        ):
            blocks[:] = replacement
            validate(f"{title} {label}", report, f"{title} {error}" if error else None)


def _ddq_discrepancies_and_content(validate, fixture):
    report = deepcopy(fixture)
    blocks = _blocks(report, "Discrepancies and follow-ups")
    blocks.insert(0, {"type": "text", "text": "Review the verdict mix below."})
    validate(
        "rejects discrepancies with a non-stacked lead",
        report,
        "Discrepancies and follow-ups must lead with stacked",
    )
    blocks.pop(0)
    findings_index = blocks.index(_block(blocks, "findings"))
    questions_index = blocks.index(_block(blocks, "questions"))
    blocks[findings_index], blocks[questions_index] = blocks[questions_index], blocks[findings_index]
    validate(
        "rejects discrepancies with questions before findings",
        report,
        "Discrepancies and follow-ups must order stacked, findings, questions",
    )

    report = deepcopy(fixture)
    blocks = _blocks(report, "Discrepancies and follow-ups")
    _block(blocks, "stacked")["title"] = "Visual evidence"
    validate("rejects generic Visual evidence", report, "Generic 'Visual evidence' placeholders are prohibited")
    report = deepcopy(fixture)
    analysis = _blocks(report, "Firm reconciliation")[1]
    analysis["title"] = f"Analysis — {analysis['title']}"
    validate("rejects a duplicate Analysis prefix", report, "Duplicate Analysis prefix in 'Analysis — Analysis —")

    _check_prohibited_language(validate, fixture, RECOMMENDATIONS)
    report = deepcopy(fixture)
    question = _block(_blocks(report, "Discrepancies and follow-ups"), "questions")["items"][0]
    question["why"] = _without_source(question["why"])
    validate("rejects an unsourced follow-up question", report, "Question 1 why must contain an [S#] tag")
    report = deepcopy(fixture)
    report["executive"]["tiles"][0]["label"] = "Verified"
    validate(
        "rejects a wrong executive tile label",
        report,
        "executive tile labels must be, in order: Contradicted, Needs review, Consistent, Not checkable",
    )


def odd_validator_checks():
    cases = (
        ("ODD report", (_odd_full_checks,)),
        ("manager comparison", (_odd_compare_checks,)),
        (
            "DDQ reconciliation",
            (_ddq_fixed_sections, _ddq_fund_threshold, _ddq_lead_flow, _ddq_discrepancies_and_content),
        ),
    )
    registered = {name: (validator, fixture) for name, validator, fixture in ANALYTICAL_REPORT_VALIDATORS}
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary)
        invalid_json = directory / "malformed.json"
        invalid_json.write_text("{", encoding="utf-8")
        for name, checks in cases:
            validator, fixture = registered[name]
            document = json.loads(fixture.read_text(encoding="utf-8"))
            validate = partial(_check_report, validator, directory / fixture.name, name)
            validate("accepts its baseline fixture", document)
            _check_cli(validator, f"{name} rejects malformed JSON", [invalid_json], 2, "Invalid JSON")
            if name == "DDQ reconciliation":
                _check_cli(
                    validator, "DDQ CLI rejects missing arguments", [], 2,
                    "usage: validate_ddq_report.py <report.json>",
                )
            else:
                _check_cli(
                    validator, f"{name} rejects a missing input file", [directory / "missing.json"],
                    2, "Unable to read",
                )
                report = deepcopy(document)
                del report["meta"]["mode"]
                validate("rejects missing meta.mode", report, "meta.mode must be 'full' or 'compare'")
            for run_checks in checks:
                run_checks(validate, document)
