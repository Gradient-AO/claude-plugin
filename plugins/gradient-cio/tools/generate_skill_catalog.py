#!/usr/bin/env python3
"""Generate the public skill catalog and lightweight in-chat menu."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import PLUGIN_MANIFEST_PATH, PLUGIN_ROOT, SKILLS_DIR, parse_skill_frontmatter

ROOT = PLUGIN_ROOT
SKILLS = SKILLS_DIR
README = ROOT / "README.md"
MENU = SKILLS / "gradient-menu" / "SKILL.md"
PLUGIN_MANIFEST = PLUGIN_MANIFEST_PATH
REQUIREMENTS = (
    SKILLS / "gradient-setup" / "references" / "skill-requirements.md"
)

GROUP_ORDER = (
    "Start",
    "Portfolio reports",
    "Public Market Portfolios",
    "Decisions",
    "Managers",
    "Quick Takes",
)

EXAMPLES = {
    "Start": "Show the GradientCIO workflow menu.",
    "Quick Takes": "Create a Portfolio Lens Quick Take on a global 60/40.",
    "Portfolio reports": "Review our total portfolio for the quarter.",
    "Public Market Portfolios": "Review my stock and ETF portfolio and flag recent filing changes.",
    "Decisions": "Draft an IC memo for this allocation change.",
    "Managers": "Assess this manager against its benchmark.",
    "On hold": "Show workflows currently on hold.",
}
STATUSES = ("core", "blocked", "paused", "alias")

README_BEGIN = "<!-- BEGIN GENERATED SKILL CATALOG -->"
README_END = "<!-- END GENERATED SKILL CATALOG -->"
MENU_BEGIN = "<!-- BEGIN GENERATED SKILL MENU -->"
MENU_END = "<!-- END GENERATED SKILL MENU -->"

frontmatter = parse_skill_frontmatter


def descriptions() -> dict[str, dict[str, str]]:
    """Return every installed skill's catalog copy keyed by public name."""
    result: dict[str, dict[str, str]] = {}
    for skill_file in sorted(SKILLS.glob("*/SKILL.md")):
        data = frontmatter(skill_file)
        name = data.get("name", "")
        description = data.get("description", "")
        summary = data.get("summary", "")
        required_metadata = (
            "group",
            "subject",
            "output",
            "menu_order",
            "modules",
            "contracts",
            "handoffs",
            "status",
        )
        if (
            not name
            or not description
            or not summary
            or any(not data.get(key) for key in required_metadata)
        ):
            raise ValueError(
                f"{skill_file}: catalog metadata is incomplete"
            )
        if data["group"] not in GROUP_ORDER:
            raise ValueError(f"{skill_file}: unsupported group {data['group']}")
        if data["status"] not in STATUSES:
            raise ValueError(f"{skill_file}: unsupported status {data['status']}")
        if data["status"] in {"blocked", "paused"}:
            if not data.get("status_reason") or not re.fullmatch(
                r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", data.get("status_reason_code", "")
            ):
                raise ValueError(
                    f"{skill_file}: {data['status']} skill requires status_reason "
                    "and a snake_case status_reason_code"
                )
        if not data["menu_order"].isdigit():
            raise ValueError(f"{skill_file}: menu_order must be an integer")
        if len(summary.split()) > 12:
            raise ValueError(
                f"{skill_file}: metadata.summary exceeds 12 words"
            )
        result[name] = {
            "description": description,
            "summary": summary,
            "status_reason": data.get("status_reason", ""),
            "status_reason_code": data.get("status_reason_code", ""),
            "domain_listing": data.get("domain_listing", ""),
            "oauth_scopes": data.get("oauth_scopes", ""),
            **{key: data[key] for key in required_metadata},
        }
    return result


def grouped_items(
    items: dict[str, dict[str, str]],
) -> dict[str, list[tuple[str, dict[str, str]]]]:
    """Group and order skills entirely from their frontmatter metadata."""
    grouped: dict[str, list[tuple[str, dict[str, str]]]] = {
        **{group: [] for group in GROUP_ORDER},
        "Blocked": [],
        "Paused": [],
    }
    for name, item in items.items():
        if item["status"] == "alias":
            continue
        destination = (
            "Blocked" if item["status"] == "blocked"
            else "Paused" if item["status"] == "paused"
            else item["group"]
        )
        grouped[destination].append((name, item))
    for rows in grouped.values():
        rows.sort(key=lambda row: (int(row[1]["menu_order"]), row[0]))
    return grouped


def scope_requirement_label(oauth_scopes: str) -> str:
    """Render an user-facing scope requirement badge from metadata.oauth_scopes."""
    scopes = [scope.strip() for scope in oauth_scopes.split(",") if scope.strip()]
    if not scopes:
        return ""
    if scopes == ["portfolio:import"]:
        return "Requires import scope (`portfolio:import`)"
    joined = ", ".join(f"`{scope}`" for scope in scopes)
    return f"Requires OAuth scope {joined}"


def readme_modules_cell(item: dict[str, str]) -> str:
    """Format the README Modules column, including any OAuth scope gate."""
    scope_label = scope_requirement_label(item.get("oauth_scopes", ""))
    if not scope_label:
        return item["modules"]
    return f"{item['modules']} ({scope_label})"


def status_note(item: dict[str, str]) -> str:
    return (
        f"On hold — {item['status_reason']} No ETA announced. "
        f"(`{item['status_reason_code']}`)"
    )


def display_groups(
    items: dict[str, dict[str, str]],
) -> dict[str, list[tuple[str, dict[str, str]]]]:
    """Merge internal blocked/paused states into one user-facing label."""
    grouped = grouped_items(items)
    on_hold = sorted(
        [*grouped.pop("Blocked"), *grouped.pop("Paused")],
        key=lambda row: (int(row[1]["menu_order"]), row[0]),
    )
    return {**grouped, "On hold": on_hold}


def readme_catalog(items: dict[str, dict[str, str]]) -> str:
    """Build the grouped README catalog from frontmatter descriptions."""
    lines = [
        README_BEGIN,
        "Start with `gradient-menu` to browse commands in chat or "
        "`gradient-setup` to check connection and data readiness.",
        "",
    ]
    for group, rows in display_groups(items).items():
        if not rows:
            continue
        lines.extend((
            f"### {group}",
            "",
            "| Skill | Produces / routes | Modules |",
            "|---|---|---|",
        ))
        lines.extend(
            f"| `{name}` | "
            f"{status_note(item) if item['status_reason_code'] else item['description']} "
            f"| {readme_modules_cell(item)} |"
            for name, item in rows
        )
        lines.append("")
    lines.append(README_END)
    return "\n".join(lines)


def menu_catalog(items: dict[str, dict[str, str]]) -> str:
    """Build the concise in-chat command menu."""
    plugin_name = json.loads(
        PLUGIN_MANIFEST.read_text(encoding="utf-8")
    )["name"]
    lines = [
        MENU_BEGIN,
        "For connection, entitlement, or data-readiness checks, use "
        f"`/{plugin_name}:gradient-setup`.",
        "",
    ]
    domain_groups: dict[str, list[tuple[str, dict[str, str]]]] = {
        group: [] for group in GROUP_ORDER
    }
    for name, item in items.items():
        if item["status"] == "alias":
            continue
        if item["status"] == "core" or item["status"] == "blocked":
            domain_groups[item["group"]].append((name, item))
        elif item["domain_listing"] == "true":
            domain_groups[item["group"]].append((name, item))
    for rows in domain_groups.values():
        rows.sort(key=lambda row: (int(row[1]["menu_order"]), row[0]))

    for group, rows in domain_groups.items():
        if not rows:
            continue
        lines.append(f"## {group}")
        lines.extend(
            (
                f"- `/{plugin_name}:{name}`"
                + (
                    " [On hold]"
                    if item["status"] in {"blocked", "paused"}
                    else ""
                )
                + (
                    f" [{scope_requirement_label(item['oauth_scopes'])}]"
                    if item.get("oauth_scopes")
                    else ""
                )
                + f" — {item['summary']}"
                + (
                    f" Next: {item['handoffs'].replace(',', ', ')}."
                    if item["handoffs"] != "none"
                    else ""
                )
            )
            for name, item in rows
        )
        lines.extend(("", f'Example: “{EXAMPLES[group]}”', ""))
    on_hold_rows = display_groups(items)["On hold"]
    if on_hold_rows:
        lines.append("## On hold")
        lines.extend(
            f"- `/{plugin_name}:{name}` — {status_note(item)}"
            for name, item in on_hold_rows
        )
        lines.extend(("", f'Example: “{EXAMPLES["On hold"]}”', ""))
    lines.extend(
        (
            "Recommend one command when the task is clear. For multi-step work, "
            "name the first command and its likely hand-off.",
            MENU_END,
        )
    )
    return "\n".join(lines)


def replace_between(
    text: str,
    begin: str,
    end: str,
    replacement: str,
) -> str:
    pattern = re.compile(
        rf"{re.escape(begin)}.*?{re.escape(end)}",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise ValueError(f"missing generated markers {begin} / {end}")
    return pattern.sub(lambda _match: replacement, text)


def requirements_names() -> set[str]:
    """Read public skill names from the readiness requirements table."""
    names: set[str] = set()
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        match = re.match(
            r"\|\s*(?:Core|Blocked|Paused)\s*\|\s*(gradient-[^|]+?)\s*\|",
            line,
        )
        if match:
            names.add(match.group(1).split(" — ", 1)[0].strip())
    return names


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    items = descriptions()
    installed = {
        name for name, item in items.items() if item["status"] != "alias"
    }
    required = requirements_names()
    if installed != required:
        raise SystemExit(
            "skill-requirements mismatch; "
            f"missing={sorted(installed - required)}, "
            f"stale={sorted(required - installed)}"
        )

    readme_text = README.read_text(encoding="utf-8")
    menu_text = MENU.read_text(encoding="utf-8")
    expected_readme = replace_between(
        readme_text,
        README_BEGIN,
        README_END,
        readme_catalog(items),
    )
    expected_menu = replace_between(
        menu_text,
        MENU_BEGIN,
        MENU_END,
        menu_catalog(items),
    )

    changed = []
    for path, current, expected in (
        (README, readme_text, expected_readme),
        (MENU, menu_text, expected_menu),
    ):
        if current == expected:
            continue
        changed.append(str(path.relative_to(ROOT)))
        if not args.check:
            path.write_text(expected, encoding="utf-8")

    if args.check and changed:
        raise SystemExit(
            "generated skill catalog is stale: " + ", ".join(changed)
        )
    print("skill catalog is current" if not changed else "updated " + ", ".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
