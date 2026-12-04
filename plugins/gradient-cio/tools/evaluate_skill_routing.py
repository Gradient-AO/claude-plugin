#!/usr/bin/env python3
"""Evaluate routing fixtures against installed skill descriptions with Claude."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

if str(pathlib.Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from _common import (
    PLUGIN_ROOT,
    SKILLS_DIR,
    parse_skill_frontmatter,
    resolve_claude_command,
)

ROOT = PLUGIN_ROOT
FIXTURES = ROOT / "tests" / "fixtures" / "skill-routing.json"
SKILLS = SKILLS_DIR


def evaluate_setup_organization_selection(claude_command: list[str]) -> int:
    """Evaluate the setup skill's next action against fictional org results."""
    setup = (SKILLS / "gradient-setup" / "SKILL.md").read_text(encoding="utf-8")
    instructions = setup.split("## 1. Connection", 1)[1].split("## 3.", 1)[0]
    office = {"id": "org_example_office", "name": "Example Investment Office", "is_default": True}
    treasury = {"id": "org_example_treasury", "name": "Example Treasury Workspace", "is_default": False}
    cases = [
        {"id": "ambiguous", "prompt": "Check my Gradient setup.", "organizations": [office, treasury]},
        {"id": "named", "prompt": "Check setup for Example Treasury Workspace.", "organizations": [office, treasury]},
        {"id": "single", "prompt": "Check my Gradient setup.", "organizations": [office]},
    ]
    expected = {
        "ambiguous": {"action": "ask", "organization_id": None},
        "named": {"action": "get_gradient_capabilities", "organization_id": treasury["id"]},
        "single": {"action": "get_gradient_capabilities", "organization_id": office["id"]},
    }
    prompt = (
        "Simulate the next setup action after list_organizations has returned its data. "
        "Use the supplied skill instructions. Do not call tools. Return only a JSON object "
        'keyed by case ID, with each value consisting of "action" (ask or '
        'get_gradient_capabilities) and "organization_id" (the tool argument, or null if asking).\n'
        f"SKILL INSTRUCTIONS:\n{instructions}\nCASES:\n{json.dumps(cases)}"
    )
    completed = subprocess.run(
        [*claude_command, "-p", "--output-format", "json"],
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )
    if completed.returncode != 0:
        print(completed.stderr or completed.stdout, file=sys.stderr)
        return completed.returncode
    try:
        payload = json.loads(completed.stdout)
        result = payload.get("result", payload)
        if isinstance(result, str):
            result = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", result.strip()))
    except (AttributeError, json.JSONDecodeError):
        result = None
    if result != expected:
        print(f"FAIL — setup organization choices: {result!r}", file=sys.stderr)
        return 1
    print("PASS — setup asks when ambiguous and selects the correct explicit or sole organization")
    return 0


def _installed_skills() -> list[dict[str, str]]:
    installed: list[dict[str, str]] = []
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        data = parse_skill_frontmatter(path)
        installed.append(
            {
                "name": data.get("name", ""),
                "description": data.get("description", ""),
            }
        )
    return installed


def _extract_result(stdout: str) -> list[dict[str, str]]:
    payload = json.loads(stdout)
    result = payload.get("result", payload) if isinstance(payload, dict) else payload
    if isinstance(result, str):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", result.strip())
        result = json.loads(cleaned)
    if isinstance(result, dict):
        result = result.get("routes", [])
    if not isinstance(result, list):
        raise ValueError("Claude result must be a JSON array or an object with routes")
    return [
        {"id": str(item.get("id", "")), "selected": str(item.get("selected", ""))}
        for item in result
        if isinstance(item, dict)
    ]


def _prompt(
    installed: list[dict[str, str]],
    batch: list[dict[str, object]],
    offset: int,
) -> str:
    cases = [
        {
            "id": str(offset + index),
            "prompt": item["prompt"],
            "avoid": item.get("not"),
        }
        for index, item in enumerate(batch)
    ]
    return (
        "Route each user prompt to an installed active GradientCIO skill or "
        '"NO_MATCH" when no active skill delivers the requested workflow '
        "(for example, when the relevant skill description starts with "
        '"[Paused" or "[Blocked" or the requested capability is not advertised). '
        "Never select a skill whose description starts with '[Paused' or '[Blocked'. "
        "Use only the skill descriptions and the user's requested deliverable. "
        "The avoid field identifies a known wrong route. Return JSON only as "
        '[{"id":"0","selected":"gradient-example"}] in the same order.\n\n'
        f"INSTALLED SKILLS:\n{json.dumps(installed, ensure_ascii=False)}\n\n"
        f"CASES:\n{json.dumps(cases, ensure_ascii=False)}"
    )


def evaluate(
    claude_command: list[str],
    batch_size: int,
    require_claude: bool,
) -> int:
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    installed = _installed_skills()
    failures: list[str] = []
    for offset in range(0, len(fixtures), batch_size):
        batch = fixtures[offset : offset + batch_size]
        completed = subprocess.run(
            [*claude_command, "-p", "--output-format", "json"],
            input=_prompt(installed, batch, offset),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if completed.returncode != 0:
            combined_output = completed.stdout + completed.stderr
            if "Not logged in" in combined_output and not require_claude:
                print("SKIP — Claude CLI is not logged in; routing evaluation not run")
                return 0
            print(completed.stdout, end="")
            print(completed.stderr, end="", file=sys.stderr)
            return completed.returncode
        try:
            routes = _extract_result(completed.stdout)
        except (json.JSONDecodeError, ValueError) as error:
            print(f"FAIL — invalid Claude routing result: {error}", file=sys.stderr)
            print(completed.stdout, file=sys.stderr)
            return 1
        by_id = {route["id"]: route["selected"] for route in routes}
        for index, fixture in enumerate(batch):
            case_id = str(offset + index)
            selected = by_id.get(case_id, "<missing>")
            expected = fixture.get("expected")
            avoid = fixture.get("not")
            avoid_set = (
                {str(item) for item in avoid}
                if isinstance(avoid, list)
                else ({str(avoid)} if avoid else set())
            )
            if expected is None or expected == "NO_MATCH":
                allowed = {"NO_MATCH", "gradient-setup", "gradient-menu"} - avoid_set
                if selected not in allowed:
                    failures.append(
                        f"{case_id}: expected one of {sorted(allowed)} (not {sorted(avoid_set)}), "
                        f"got {selected} for {fixture['prompt']!r}"
                    )
            elif selected != expected:
                failures.append(
                    f"{case_id}: expected {expected}, got {selected} "
                    f"for {fixture['prompt']!r}"
                )
    if failures:
        print("FAIL — Claude routing evaluation")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"PASS — Claude routed all {len(fixtures)} fixtures as expected")
    return evaluate_setup_organization_selection(claude_command)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-claude", action="store_true")
    parser.add_argument("--batch-size", type=int, default=50)
    args = parser.parse_args()
    claude_command = resolve_claude_command()
    if claude_command is None:
        if args.require_claude:
            print("FAIL — Claude CLI is required but unavailable", file=sys.stderr)
            return 2
        print("SKIP — Claude CLI unavailable; routing evaluation not run")
        return 0
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    return evaluate(claude_command, args.batch_size, args.require_claude)


if __name__ == "__main__":
    raise SystemExit(main())
