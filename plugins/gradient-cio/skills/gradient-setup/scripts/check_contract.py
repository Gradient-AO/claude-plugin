#!/usr/bin/env python3
"""Check responses and resolve chained arguments from contracts.json.

Usage: python check_contract.py contracts.json <probe_id> response.json [--responses-dir responses_dir]
       python check_contract.py --resolve-args contracts.json <probe_id> responses_dir [--organization-id <id>]
       python check_contract.py --next-page contracts.json <probe_id> responses_dir [--organization-id <id>]
       python check_contract.py --validate-connector contracts.json capabilities.json
       python check_contract.py --validate-mode contracts.json <skill> <mode> capabilities.json [responses_dir]
Prints PASS, FAIL, or NOT RUN; exit code 0 = success, 1 = fail, 2 = not run.
Paths use dots and [n] indexes, e.g. "organizations[0].id". An empty list counts as present.
"""
import json, math, re, sys

MISSING = object()
PLACEHOLDER = re.compile(r"^<([a-z0-9_]+):([^>]+)>$")
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


class FixtureNotReady(ValueError):
    """Valid probe evidence establishes that no eligible fixture exists."""


def get(obj, path):
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", path):
        if part.startswith("["):
            i = int(part[1:-1])
            if not isinstance(obj, list) or i >= len(obj):
                return MISSING
            obj = obj[i]
        else:
            if not isinstance(obj, dict) or part not in obj:
                return MISSING
            obj = obj[part]
    return obj

def load(p):
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh)
    if isinstance(d, list) and d and isinstance(d[0], dict) and "text" in d[0]:   # MCP content wrapper
        d = json.loads(d[0]["text"])
    return d

def probe_by_id(contracts, probe_id):
    return next((p for p in contracts["probes"] if p["id"] == probe_id), None)

def capability_is_usable(capabilities, name):
    return (
        type(get(capabilities, f"product_entitlements.{name}")) is bool
        and get(capabilities, f"effective_capabilities.{name}") is True
        and get(capabilities, f"capability_access_modes.{name}") in ("live", "illustrative")
    )

def probe_access_blocker(probe, capabilities):
    required = probe.get("required_capabilities", [])
    if not required:
        return None
    missing = [name for name in required if not capability_is_usable(capabilities, name)]
    if missing:
        return "requires usable " + " and ".join(missing) + " access"
    rows = get(capabilities, "tools")
    tool = next(
        (row for row in rows if isinstance(row, dict) and row.get("name") == probe["tool"]),
        None,
    ) if isinstance(rows, list) else None
    if tool is None:
        return f"{probe['tool']} is not advertised"
    if tool.get("available") is not True or tool.get("access_mode") not in ("live", "illustrative"):
        return tool.get("availability_reason") or f"{probe['tool']} has no usable access"
    return None

def resolve_value(value, contracts, responses_dir, organization_id=None):
    if isinstance(value, dict):
        return {k: resolve_value(v, contracts, responses_dir, organization_id) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve_value(v, contracts, responses_dir, organization_id) for v in value]
    if not isinstance(value, str):
        return value
    match = PLACEHOLDER.fullmatch(value)
    if not match:
        return value
    dependency_id, path = match.groups()
    dependency = probe_by_id(contracts, dependency_id)
    if dependency is None:
        raise ValueError(f"unknown dependency probe {dependency_id}")
    if dependency.get("pme_lookup") and path == "selected_commitment_id":
        commitment_id, cursor = scan_pme_exposure(contracts, dependency, responses_dir)
        if commitment_id is not None:
            return commitment_id
        if cursor is not None:
            raise ValueError(f"dependency {dependency_id} is incomplete; follow next_cursor")
        raise FixtureNotReady("no exposure returned pme_ready: true")
    response_path = responses_dir / f"{dependency_id}.json"
    if not response_path.is_file():
        if path == "strategy_lab_session" and dependency.get("args", {}).get("domain") == "private-markets-pme":
            # Distinguish an exhausted fixture search from a missing builder result.
            resolve_value(dependency["args"]["commitment_id"], contracts, responses_dir)
        raise ValueError(f"missing dependency response {response_path}")
    response = load(response_path)
    if dependency_id == "orgs" and path in {"selected_organization.id", "organizations[0].id"}:
        return resolve_organization_id(response, organization_id)
    if dependency.get("public_market_example_lookup") and path == "selected_example_id":
        ok, message = _validate_probe_response(contracts, dependency, response)
        if not ok:
            raise ValueError(message)
        return resolve_public_market_example(response)
    if path == "strategy_lab_session" and (
        dependency.get("equals_args") or dependency.get("required_capabilities")
    ):
        ok, message = _validate_probe_response(contracts, dependency, response, responses_dir)
        if not ok:
            raise ValueError(message)
    resolved = get(response, path)
    if resolved is MISSING or resolved is None:
        raise ValueError(f"dependency {dependency_id} has no non-null {path}")
    return resolved


def scan_pme_exposure(contracts, probe, responses_dir):
    """Read contiguous saved pages in tool order; return a selection or the next cursor."""
    portfolio_id = resolve_value(probe["args"]["portfolio_id"], contracts, responses_dir)
    seen_cursors = set()
    seen_commitments = set()
    cursor = None
    page_number = 1
    while True:
        suffix = "" if page_number == 1 else f".{page_number}"
        path = responses_dir / f"{probe['id']}{suffix}.json"
        if not path.is_file():
            if cursor is not None:
                return None, cursor
            raise ValueError(f"missing dependency response {path}")
        page = load(path)
        ok, message = _validate_probe_response(contracts, probe, page)
        if not ok:
            raise ValueError(message)
        if get(page, "portfolio.portfolio_id") != portfolio_id:
            raise ValueError(f"{path.name} returned a different portfolio_id")
        rows = page["exposures"]
        row_ids = {row["commitment_id"] for row in rows}
        if len(row_ids) != len(rows) or seen_commitments & row_ids:
            raise ValueError(f"{path.name} repeated exposure commitment IDs")
        seen_commitments.update(row_ids)
        cursor = page["next_cursor"]
        if cursor in seen_cursors:
            raise ValueError(f"{path.name} repeated a pagination cursor")
        selected = next((row["commitment_id"] for row in rows if row["pme_ready"] is True), None)
        if selected is not None or not page["has_more"]:
            return selected, None
        seen_cursors.add(cursor)
        page_number += 1


def resolve_public_market_example(response):
    examples = [
        row for row in response["portfolios"] if row["record_kind"] == "example"
    ]
    if not examples:
        raise FixtureNotReady("no canonical Public Market Portfolio example was returned")
    if len(examples) != 1 or examples[0]["access_mode"] != "illustrative":
        raise ValueError("expected exactly one illustrative example portfolio")
    return examples[0]["public_market_portfolio_id"]


def resolve_organization_id(response, requested_id):
    rows = get(response, "organizations")
    if not isinstance(rows, list) or not rows:
        raise ValueError("the organization list returned no choices")
    ids = [row.get("id") for row in rows if isinstance(row, dict)]
    if len(ids) != len(rows) or any(not isinstance(value, str) or not value for value in ids):
        raise ValueError("the organization list contains an invalid ID")
    if requested_id is not None:
        if ids.count(requested_id) != 1:
            raise ValueError("--organization-id must match exactly one returned organization")
        return requested_id
    if len(ids) != 1:
        raise ValueError("multiple organizations returned; select one and pass --organization-id")
    return ids[0]

def placeholder_dependencies(value):
    if isinstance(value, dict):
        return {item for child in value.values() for item in placeholder_dependencies(child)}
    if isinstance(value, list):
        return {item for child in value for item in placeholder_dependencies(child)}
    match = PLACEHOLDER.fullmatch(value) if isinstance(value, str) else None
    return {match.group(1)} if match else set()

def validate_manifest(contracts, public_tools=None):
    probes = contracts.get("probes")
    if not isinstance(probes, list):
        return ["probes is not a list"]
    errors = []
    probe_ids = [
        probe.get("id")
        for probe in probes
        if isinstance(probe, dict)
    ]
    if len(probe_ids) != len(probes) or any(
        not isinstance(probe_id, str) or not probe_id
        for probe_id in probe_ids
    ):
        return ["every probe must have a non-empty string id"]
    if len(probe_ids) != len(set(probe_ids)):
        errors.append("probe ids are not unique")
    known_ids = set(probe_ids)
    allowed_tools = set(public_tools) if public_tools is not None else None
    for index, probe in enumerate(probes):
        probe_id = probe["id"]
        declared = probe.get("depends_on", [])
        if not isinstance(declared, list):
            errors.append(f"{probe_id}: depends_on is not a list")
            continue
        unknown = set(declared) - known_ids
        later = {
            dependency
            for dependency in declared
            if dependency in known_ids
            and probe_ids.index(dependency) >= index
        }
        used = placeholder_dependencies(probe.get("args", {}))
        if unknown:
            errors.append(f"{probe_id}: unknown {sorted(unknown)}")
        if later:
            errors.append(f"{probe_id}: non-prior {sorted(later)}")
        undeclared = used - set(declared)
        if undeclared:
            errors.append(
                f"{probe_id}: placeholders reference undeclared "
                f"dependencies {sorted(undeclared)}"
            )
        tool_name = probe.get("tool")
        if allowed_tools is not None and tool_name not in allowed_tools:
            errors.append(f"{probe_id}: unknown public tool {tool_name!r}")
        if tool_name == "get_strategy_lab_session" and {
            "demo_set_id", "return_series_ids"
        } <= probe.get("args", {}).keys():
            errors.append(f"{probe_id}: never send both demo_set_id and return_series_ids")
        if "required_capabilities" in probe and (
            not _unique_names(probe["required_capabilities"])
            or not probe["required_capabilities"]
            or "capabilities_summary" not in declared
        ):
            errors.append(f"{probe_id}: required_capabilities requires capability names and capabilities_summary")
        equals_args = probe.get("equals_args", {})
        if not isinstance(equals_args, dict) or any(
            not isinstance(path, str) or not path
            or not isinstance(arg, str) or arg not in probe.get("args", {})
            for path, arg in equals_args.items()
        ):
            errors.append(f"{probe_id}: equals_args must map response paths to declared arguments")
        equals_one_of = probe.get("equals_one_of", {})
        if not isinstance(equals_one_of, dict) or any(
            not isinstance(path, str) or not path
            or not isinstance(values, list) or not values
            for path, values in equals_one_of.items()
        ):
            errors.append(f"{probe_id}: equals_one_of must map response paths to non-empty lists")
        contains = probe.get("contains", {})
        if (
            not isinstance(contains, dict)
            or any(not isinstance(path, str) or not path for path in contains)
        ):
            errors.append(f"{probe_id}: contains assertions must use non-empty paths")
        unavailable_reasons = probe.get("unavailable_reasons", [])
        if not isinstance(unavailable_reasons, list) or any(
            not isinstance(reason, str) or not reason for reason in unavailable_reasons
        ):
            errors.append(f"{probe_id}: unavailable_reasons must be a list of typed reason strings")
        equals_when_available = probe.get("equals_when_available", {})
        if not isinstance(equals_when_available, dict) or any(
            not isinstance(path, str) or not path for path in equals_when_available
        ) or (equals_when_available and "unavailable_reasons" not in probe):
            errors.append(f"{probe_id}: equals_when_available requires paths and unavailable_reasons")
        for path, assertion in probe.get("approx", {}).items():
            if not isinstance(path, str) or not isinstance(assertion, dict):
                errors.append(f"{probe_id}: invalid approx assertion")
                continue
            if not isinstance(assertion.get("unit"), str):
                errors.append(f"{probe_id}: approx {path} requires unit")
            if not _finite_number(assertion.get("expected")):
                errors.append(f"{probe_id}: approx {path} expected is not finite")
            if not _valid_tolerance(assertion):
                errors.append(f"{probe_id}: approx {path} requires a finite non-negative tolerance")
        for assertion in probe.get("reconciles", []):
            if (
                not isinstance(assertion, dict)
                or not isinstance(assertion.get("left"), str)
                or not isinstance(assertion.get("right"), str)
                or not isinstance(assertion.get("unit"), str)
                or not _valid_tolerance(assertion)
            ):
                errors.append(f"{probe_id}: invalid reconciliation assertion")
    errors.extend(_validate_minimum_connector_contract(
        contracts,
        probes,
        allowed_tools,
    ))
    errors.extend(_validate_mode_requirements(
        contracts,
        probes,
        allowed_tools,
    ))
    return errors


def _unique_names(values):
    return (
        isinstance(values, list)
        and all(isinstance(value, str) and value for value in values)
        and len(values) == len(set(values))
    )


def _validate_mode_requirements(contracts, probes, allowed_tools):
    requirements = contracts.get("mode_requirements")
    if requirements is None:
        return []
    if not isinstance(requirements, dict) or not requirements:
        return ["mode_requirements is not a non-empty object"]
    errors = []
    probes_by_id = {
        probe.get("id"): probe
        for probe in probes
        if isinstance(probe, dict) and isinstance(probe.get("id"), str)
    }
    for skill, modes in requirements.items():
        if not isinstance(skill, str) or not skill or not isinstance(modes, dict):
            errors.append("mode_requirements contains an invalid skill entry")
            continue
        for mode, requirement in modes.items():
            label = f"mode_requirements.{skill}.{mode}"
            if (
                not isinstance(mode, str)
                or not mode
                or not isinstance(requirement, dict)
            ):
                errors.append(f"{label} is not an object")
                continue
            required_tools = requirement.get("required_tools")
            required_probe_ids = requirement.get("required_probe_ids")
            if not _unique_names(requirement.get("required_capabilities", [])):
                errors.append(f"{label}.required_capabilities must be unique strings")
            if (
                not isinstance(required_tools, list)
                or any(not isinstance(tool, str) or not tool for tool in required_tools)
                or len(required_tools) != len(set(required_tools or []))
            ):
                errors.append(f"{label}.required_tools must be unique strings")
                required_tools = []
            if (
                not isinstance(required_probe_ids, list)
                or any(
                    not isinstance(probe_id, str) or not probe_id
                    for probe_id in required_probe_ids
                )
                or len(required_probe_ids)
                != len(set(required_probe_ids or []))
            ):
                errors.append(
                    f"{label}.required_probe_ids must be unique strings"
                )
                required_probe_ids = []
            if allowed_tools is not None:
                unknown_tools = set(required_tools) - allowed_tools
                if unknown_tools:
                    errors.append(
                        f"{label} references unknown public tools "
                        f"{sorted(unknown_tools)}"
                    )
            unknown_probe_ids = set(required_probe_ids) - set(probes_by_id)
            if unknown_probe_ids:
                errors.append(
                    f"{label} references unknown probes "
                    f"{sorted(unknown_probe_ids)}"
                )
            probe_tools = {
                probes_by_id[probe_id].get("tool")
                for probe_id in required_probe_ids
                if probe_id in probes_by_id
            }
            uncovered_tools = set(required_tools) - probe_tools
            if uncovered_tools:
                errors.append(
                    f"{label} required tools lack mode probes "
                    f"{sorted(uncovered_tools)}"
                )
    return errors


def _validate_minimum_connector_contract(contracts, probes, allowed_tools):
    contract = contracts.get("minimum_connector_contract")
    if contract is None:
        return []
    if not isinstance(contract, dict):
        return ["minimum_connector_contract is not an object"]
    errors = []
    minimum_version = contract.get("minimum_service_version")
    if not isinstance(minimum_version, str) or SEMVER.fullmatch(minimum_version) is None:
        errors.append("minimum_connector_contract minimum_service_version is not semver")
    epoch = contract.get("compatibility_epoch")
    if not isinstance(epoch, int) or isinstance(epoch, bool) or epoch < 1:
        errors.append("minimum_connector_contract compatibility_epoch is not a positive integer")
    other_epochs = contract.get("also_supported_compatibility_epochs", [])
    if (
        not isinstance(other_epochs, list)
        or any(type(value) is not int or type(epoch) is not int or value <= epoch for value in other_epochs)
        or len(other_epochs) != len(set(other_epochs))
    ):
        errors.append("also_supported_compatibility_epochs must list unique epochs above compatibility_epoch")
    required_tools = contract.get("required_tools")
    if (
        not isinstance(required_tools, list)
        or any(not isinstance(tool, str) or not tool for tool in required_tools)
        or len(required_tools) != len(set(required_tools or []))
    ):
        errors.append("minimum_connector_contract required_tools must be unique strings")
        required_tools = []
    elif allowed_tools is not None:
        unknown_tools = set(required_tools) - allowed_tools
        if unknown_tools:
            errors.append(
                "minimum_connector_contract references unknown public tools "
                f"{sorted(unknown_tools)}"
            )
    required_probe_ids = contract.get("required_probe_ids")
    probe_ids = {
        probe.get("id")
        for probe in probes
        if isinstance(probe, dict)
    }
    if (
        not isinstance(required_probe_ids, list)
        or any(
            not isinstance(probe_id, str) or not probe_id
            for probe_id in required_probe_ids
        )
        or len(required_probe_ids) != len(set(required_probe_ids or []))
    ):
        errors.append("minimum_connector_contract required_probe_ids must be unique strings")
        required_probe_ids = []
    else:
        unknown_probe_ids = set(required_probe_ids) - probe_ids
        if unknown_probe_ids:
            errors.append(
                "minimum_connector_contract references unknown probes "
                f"{sorted(unknown_probe_ids)}"
            )
    required_paths = contract.get("required_response_field_paths")
    if not isinstance(required_paths, dict) or not required_paths:
        errors.append(
            "minimum_connector_contract required_response_field_paths is not an object"
        )
        return errors
    path_tools = set(required_paths)
    undeclared_path_tools = path_tools - set(required_tools)
    if undeclared_path_tools:
        errors.append(
            "minimum_connector_contract response paths reference undeclared tools "
            f"{sorted(undeclared_path_tools)}"
        )
    tools_without_paths = set(required_tools) - path_tools
    if tools_without_paths:
        errors.append(
            "minimum_connector_contract required tools lack response paths "
            f"{sorted(tools_without_paths)}"
        )
    envelope = set(contracts.get("envelope", []))
    for tool, paths in required_paths.items():
        if (
            not isinstance(paths, list)
            or not paths
            or any(not isinstance(path, str) or not path for path in paths)
            or len(paths) != len(set(paths or []))
        ):
            errors.append(
                f"minimum_connector_contract {tool} response paths must be unique strings"
            )
            continue
        asserted_paths = set()
        for probe in probes:
            if not isinstance(probe, dict) or probe.get("tool") != tool:
                continue
            asserted_paths.update(probe.get("required", []))
            asserted_paths.update(probe.get("non_null", []))
            asserted_paths.update(probe.get("equals", {}))
            asserted_paths.update(probe.get("approx", {}))
            if probe.get("envelope", True):
                asserted_paths.update(envelope)
        unasserted_paths = set(paths) - asserted_paths
        if unasserted_paths:
            errors.append(
                f"minimum_connector_contract {tool} paths are not probed "
                f"{sorted(unasserted_paths)}"
            )
    required_probe_tools = {
        probe.get("tool")
        for probe in probes
        if isinstance(probe, dict) and probe.get("id") in required_probe_ids
    }
    uncovered_tools = set(required_tools) - required_probe_tools
    if uncovered_tools:
        errors.append(
            "minimum_connector_contract required tools lack required probes "
            f"{sorted(uncovered_tools)}"
        )
    return errors

def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def _valid_tolerance(assertion):
    tolerances = [
        assertion.get("absolute_tolerance"),
        assertion.get("relative_tolerance"),
    ]
    supplied = [value for value in tolerances if value is not None]
    return bool(supplied) and all(_finite_number(value) and value >= 0 for value in supplied)

def _approximately_equal(actual, expected, assertion):
    if not _finite_number(actual) or not _finite_number(expected):
        return False
    absolute = assertion.get("absolute_tolerance", 0)
    relative = assertion.get("relative_tolerance", 0)
    return math.isclose(actual, expected, rel_tol=relative, abs_tol=absolute)

def _contains(actual, expected):
    if isinstance(actual, list) and not isinstance(expected, list):
        return any(_contains(item, expected) for item in actual)
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and _contains(actual[key], value)
            for key, value in expected.items()
        )
    if isinstance(expected, list):
        return isinstance(actual, list) and all(
            any(_contains(item, expected_item) for item in actual)
            for expected_item in expected
        )
    return actual == expected

def load_and_validate_catalog(contracts_path):
    sibling_catalog_path = contracts_path.with_name("public-tools.json")
    try:
        plugin_catalog_path = (
            contracts_path.parents[3] / "shared" / "public-tools.json"
        )
    except IndexError:
        plugin_catalog_path = sibling_catalog_path
    catalog_path = (
        plugin_catalog_path
        if plugin_catalog_path.is_file()
        else sibling_catalog_path
    )
    if not catalog_path.is_file():
        return None, [f"missing generated public-tool catalog {catalog_path}"]
    catalog = load(catalog_path)
    if (
        not isinstance(catalog, dict)
        or catalog.get("generated") is not True
        or not isinstance(catalog.get("tools"), list)
    ):
        return None, ["public-tools.json is not a generated tool catalog"]
    tools = catalog["tools"]
    if (
        any(not isinstance(tool, str) or not tool for tool in tools)
        or len(tools) != len(set(tools))
        or tools != sorted(tools)
    ):
        return None, ["public-tools.json tools must be unique sorted strings"]
    return tools, []

def resolve_args(argv):
    import pathlib
    if len(argv) not in {5, 7} or (len(argv) == 7 and argv[5] != "--organization-id"):
        raise SystemExit(__doc__)
    organization_id = argv[6] if len(argv) == 7 else None
    contracts_path = pathlib.Path(argv[2])
    contracts = load(contracts_path); probe_id = argv[3]
    public_tools, catalog_errors = load_and_validate_catalog(contracts_path)
    manifest_errors = catalog_errors + validate_manifest(
        contracts,
        public_tools,
    )
    if manifest_errors:
        print(f"FAIL manifest: {'; '.join(manifest_errors)}")
        return 1
    probe = probe_by_id(contracts, probe_id)
    if not probe:
        raise SystemExit(f"unknown probe {probe_id}")
    dependencies = probe.get("depends_on", [])
    if not isinstance(dependencies, list):
        raise SystemExit(f"invalid depends_on for {probe_id}")
    undeclared = placeholder_dependencies(probe["args"]) - set(dependencies)
    if undeclared:
        print(f"FAIL {probe_id}: undeclared dependencies {', '.join(sorted(undeclared))}")
        return 1
    unknown = [item for item in dependencies if probe_by_id(contracts, item) is None]
    if unknown:
        print(f"FAIL {probe_id}: unknown dependencies {', '.join(unknown)}")
        return 1
    responses_dir = pathlib.Path(argv[4])
    try:
        if probe.get("required_capabilities"):
            summary_path = responses_dir / "capabilities_summary.json"
            if not summary_path.is_file():
                raise ValueError(f"missing dependency response {summary_path}")
            capabilities = load(summary_path)
            selected = resolve_value("<orgs:selected_organization.id>", contracts, responses_dir, organization_id)
            if get(capabilities, "organization_context.clerk_organization_id") != selected:
                raise ValueError("capabilities_summary does not match the selected organization")
            blocker = probe_access_blocker(probe, capabilities)
            if blocker:
                raise FixtureNotReady(blocker)
        args = resolve_value(probe["args"], contracts, responses_dir, organization_id)
        if probe["tool"] == "get_strategy_lab_session" and "return_series_ids" in args:
            ids = args["return_series_ids"]
            if (
                not isinstance(ids, list) or not 1 <= len(ids) <= 20
                or any(not isinstance(series_id, str) or not series_id.strip() for series_id in ids)
                or len(ids) != len(set(ids))
            ):
                raise ValueError("return_series_ids must contain 1–20 distinct non-empty series IDs")
        if argv[1] == "--next-page":
            if not probe.get("pme_lookup"):
                raise ValueError("next-page requires a PME exposure lookup")
            commitment_id, cursor = scan_pme_exposure(contracts, probe, responses_dir)
            if commitment_id is not None:
                print(f"PASS {probe_id}: found a PME-ready commitment")
                return 0
            if cursor is None:
                raise FixtureNotReady("no exposure returned pme_ready: true")
            args["cursor"] = cursor
    except FixtureNotReady as error:
        print(f"NOT RUN {probe_id}: {error}")
        return 2
    except ValueError as error:
        print(f"FAIL {probe_id}: {error}"); return 1
    print(json.dumps(args, separators=(",", ":")))
    return 0

def validate_connector(argv):
    import pathlib
    if len(argv) != 4:
        raise SystemExit(__doc__)
    contracts_path = pathlib.Path(argv[2])
    contracts = load(contracts_path)
    capabilities = load(argv[3])
    public_tools, catalog_errors = load_and_validate_catalog(contracts_path)
    manifest_errors = catalog_errors + validate_manifest(contracts, public_tools)
    if manifest_errors:
        print(f"FAIL manifest: {'; '.join(manifest_errors)}")
        return 1
    contract = contracts["minimum_connector_contract"]
    actual_version = capabilities.get("version") if isinstance(capabilities, dict) else None
    minimum_version = contract["minimum_service_version"]
    if (
        not isinstance(actual_version, str)
        or SEMVER.fullmatch(actual_version) is None
        or tuple(map(int, SEMVER.fullmatch(actual_version).groups()))
        < tuple(map(int, SEMVER.fullmatch(minimum_version).groups()))
    ):
        print(
            "FAIL connector: service version "
            f"{actual_version!r} is below required {minimum_version}"
        )
        return 1
    identity = capabilities.get("contract_identity", {})
    actual_epoch = identity.get("compatibility_epoch") if isinstance(identity, dict) else None
    supported_epochs = [contract["compatibility_epoch"], *contract.get("also_supported_compatibility_epochs", [])]
    if type(actual_epoch) is not int or actual_epoch not in supported_epochs:
        print(
            "FAIL connector: compatibility epoch "
            f"{actual_epoch!r} is not one of {supported_epochs}"
        )
        return 1
    product_entitlements = capabilities.get("product_entitlements")
    effective_capabilities = capabilities.get("effective_capabilities")
    capability_access_modes = capabilities.get("capability_access_modes")
    if (
        not isinstance(product_entitlements, dict)
        or not isinstance(effective_capabilities, dict)
        or not isinstance(capability_access_modes, dict)
        or not capability_access_modes
    ):
        print(
            "FAIL connector: capabilities must include product_entitlements, "
            "effective_capabilities, and capability_access_modes"
        )
        return 1
    required_paths = contract["required_response_field_paths"].get("get_gradient_capabilities", [])
    missing_paths = [path for path in required_paths if get(capabilities, path) is MISSING]
    if missing_paths:
        print("FAIL connector: capability summary missing " + ", ".join(missing_paths))
        return 1
    invalid_entitlements = [
        capability for capability, entitled in product_entitlements.items() if type(entitled) is not bool
    ]
    if invalid_entitlements:
        print("FAIL connector: product_entitlements must be boolean for " + ", ".join(sorted(invalid_entitlements)))
        return 1
    required_capabilities = set(product_entitlements) | set(effective_capabilities)
    missing_access_modes = required_capabilities - set(capability_access_modes)
    if missing_access_modes:
        print(
            "FAIL connector: capability_access_modes missing "
            + ", ".join(sorted(missing_access_modes))
        )
        return 1
    invalid_access_modes = {
        capability: mode
        for capability, mode in capability_access_modes.items()
        if mode not in ("live", "illustrative", "unavailable")
    }
    if invalid_access_modes:
        print(
            "FAIL connector: invalid capability_access_modes "
            + ", ".join(
                f"{capability}={mode!r}"
                for capability, mode in sorted(invalid_access_modes.items())
            )
        )
        return 1
    inconsistent_effective_capabilities = {
        capability
        for capability, effective in effective_capabilities.items()
        if not isinstance(effective, bool)
        or effective != (capability_access_modes[capability] != "unavailable")
    }
    if inconsistent_effective_capabilities:
        print(
            "FAIL connector: effective_capabilities disagree with "
            "capability_access_modes for "
            + ", ".join(sorted(inconsistent_effective_capabilities))
        )
        return 1
    tool_rows = capabilities.get("tools", [])
    advertised_tools = {
        row.get("name")
        for row in tool_rows
        if isinstance(row, dict) and isinstance(row.get("name"), str)
    }
    missing_tools = set(contract["required_tools"]) - advertised_tools
    if missing_tools:
        print(
            "FAIL connector: missing required tools "
            + ", ".join(sorted(missing_tools))
        )
        return 1
    print(
        f"PASS connector (service {actual_version}, compatibility epoch "
        f"{actual_epoch}, {len(contract['required_tools'])} required tools, "
        f"{len(capability_access_modes)} capability access modes)"
    )
    return 0


def _validate_probe_response(contracts, probe, resp, responses_dir=None):
    pid = probe["id"]
    if isinstance(resp, dict) and "error" in resp:
        e = resp["error"]
        if not isinstance(e, dict):
            return False, f"FAIL {pid}: {e}"
        request_id = e.get("request_id") or resp.get("request_id")
        suffix = f" request_id={request_id}" if request_id else ""
        return False, f"FAIL {pid}: error {e.get('code')} http {e.get('http_status')}{suffix}"
    if probe["tool"] == "get_strategy_lab_session" and probe.get("args", {}).get("domain") == "private-markets-pme":
        if get(resp, "status") == "unavailable":
            details = ", ".join(
                f"{key}={resp[key]}" for key in ("unavailable_reason", "error_code", "http_status", "request_id")
                if resp.get(key) is not None
            )
            return False, f"FAIL {pid}: builder unavailable" + (f" ({details})" if details else "")
        # Older connectors put builder lineage inside the delivery provenance.
        if get(resp, "source_provenance") is MISSING and get(resp, "provenance.builder") is not MISSING:
            resp = {**resp, "source_provenance": resp["provenance"]}
    paths = list(probe["required"]) + (contracts["envelope"] if probe.get("envelope", True) else [])
    missing = [p for p in paths if get(resp, p) is MISSING]
    if missing:
        return False, f"FAIL {pid}: missing {', '.join(missing)}"
    if probe.get("public_market_example_lookup"):
        rows = resp["portfolios"]
        if not isinstance(rows, list) or any(
            not isinstance(row, dict)
            or not isinstance(row.get("public_market_portfolio_id"), str)
            or not row["public_market_portfolio_id"].strip()
            or (row.get("record_kind"), row.get("access_mode")) not in (
                ("example", "illustrative"), ("saved", "live"),
            )
            for row in rows
        ):
            return False, f"FAIL {pid}: invalid public-market portfolio IDs or access metadata"
        try:
            resolve_public_market_example(resp)
        except FixtureNotReady:
            if resp.get("access_mode") == "illustrative":
                return False, f"FAIL {pid}: illustrative access requires a canonical example"
        except ValueError as error:
            return False, f"FAIL {pid}: {error}"
    if probe.get("pme_lookup"):
        rows, has_more, cursor = resp["exposures"], resp["has_more"], resp["next_cursor"]
        if not isinstance(rows, list) or any(
            not isinstance(row, dict)
            or not isinstance(row.get("commitment_id"), str) or not row["commitment_id"].strip()
            or not isinstance(row.get("pme_ready"), bool)
            for row in rows
        ):
            return False, f"FAIL {pid}: invalid exposure commitment_id or pme_ready"
        if not isinstance(has_more, bool) or (
            has_more and (not rows or not isinstance(cursor, str) or not cursor.strip())
        ) or (not has_more and cursor is not None):
            return False, f"FAIL {pid}: inconsistent exposure pagination"
    null = [p for p in probe.get("non_null", []) if get(resp, p) in (MISSING, None)]
    if null:
        return False, f"FAIL {pid}: null {', '.join(null)}"
    expected_values = dict(probe.get("equals", {}))
    available_values = probe.get("equals_when_available", {})
    if "unavailable_reasons" in probe:
        status, reason = get(resp, "status"), get(resp, "reason")
        if status == "unavailable":
            if reason not in probe["unavailable_reasons"]:
                return False, f"FAIL {pid}: unexpected unavailable reason {reason!r}"
            if "analytics" in resp and resp["analytics"] is not None:
                return False, f"FAIL {pid}: unavailable analytics must be null"
        elif status in ("available", "partial"):
            if status == "partial" and (not isinstance(reason, str) or not reason):
                return False, f"FAIL {pid}: partial result requires a typed reason"
            expected_values.update(available_values)
        else:
            return False, f"FAIL {pid}: unexpected fixture status {status!r}"
    for path, arg in probe.get("equals_args", {}).items():
        if responses_dir is None:
            return False, f"FAIL {pid}: comparing {path} requires a response directory"
        try:
            expected_values[path] = resolve_value(probe["args"][arg], contracts, responses_dir)
        except ValueError as error:
            return False, f"FAIL {pid}: cannot verify {path}: {error}"
    unequal = [
        f"{p} expected {expected!r}, got {get(resp, p)!r}"
        for p, expected in expected_values.items()
        if get(resp, p) is MISSING or get(resp, p) != expected
    ]
    if unequal:
        return False, f"FAIL {pid}: {'; '.join(unequal)}"
    outside_choices = [
        f"{path} expected one of {choices!r}, got {get(resp, path)!r}"
        for path, choices in probe.get("equals_one_of", {}).items()
        if get(resp, path) not in choices
    ]
    if outside_choices:
        return False, f"FAIL {pid}: {'; '.join(outside_choices)}"
    missing_contents = [
        f"{path} does not contain {expected!r}"
        for path, expected in probe.get("contains", {}).items()
        if get(resp, path) is MISSING
        or not _contains(get(resp, path), expected)
    ]
    if missing_contents:
        return False, f"FAIL {pid}: {'; '.join(missing_contents)}"
    approximate_failures = [
        f"{path} expected approximately {assertion['expected']!r} "
        f"{assertion['unit']}, got {get(resp, path)!r}"
        for path, assertion in probe.get("approx", {}).items()
        if not _approximately_equal(
            get(resp, path),
            assertion["expected"],
            assertion,
        )
    ]
    if approximate_failures:
        return False, f"FAIL {pid}: {'; '.join(approximate_failures)}"
    reconciliation_failures = [
        f"{assertion['left']} does not reconcile to {assertion['right']} "
        f"in {assertion['unit']}"
        for assertion in probe.get("reconciles", [])
        if not _approximately_equal(
            get(resp, assertion["left"]),
            get(resp, assertion["right"]),
            {
                **assertion,
                "expected": get(resp, assertion["right"]),
            },
        )
    ]
    if reconciliation_failures:
        return False, f"FAIL {pid}: {'; '.join(reconciliation_failures)}"
    asof = get(resp, "provenance.as_of")
    val = get(resp, "validation.status")
    val_display = get(resp, "validation.display_label")
    cma_receipt = get(resp, "quality_receipt.overall_status")
    if cma_receipt is MISSING:
        cma_receipt = get(resp, "quality_receipt.status")
    val_suffix = ""
    if val is not MISSING:
        val_suffix = f", validation {val}" + (f" [{val_display}]" if val_display is not MISSING else "")
    receipt_suffix = f", quality_receipt {cma_receipt}" if cma_receipt is not MISSING else ""
    public_market_gap = ""
    if probe.get("set") == "public-market-portfolios":
        status, reason = get(resp, "status"), get(resp, "reason")
        if status in ("partial", "unavailable") and isinstance(reason, str):
            public_market_gap = f"typed {status}: {reason}"
    details = ", ".join(
        part for part in (
            public_market_gap,
            f"as of {asof}" if asof is not MISSING else "",
            val_suffix.lstrip(", "),
            receipt_suffix.lstrip(", "),
        ) if part
    )
    msg = f"PASS {pid}" + (f" ({details})" if details else "")
    return True, msg


def validate_mode(argv):
    import pathlib
    if len(argv) not in (6, 7):
        raise SystemExit(__doc__)
    contracts_path = pathlib.Path(argv[2])
    skill = argv[3]
    mode = argv[4]
    capabilities = load(argv[5])
    responses_dir = pathlib.Path(argv[6]) if len(argv) == 7 else None
    public_tools, catalog_errors = load_and_validate_catalog(contracts_path)
    contracts = load(contracts_path)
    manifest_errors = catalog_errors + validate_manifest(
        contracts,
        public_tools,
    )
    if manifest_errors:
        print(f"FAIL manifest: {'; '.join(manifest_errors)}")
        return 1
    requirement = (
        contracts.get("mode_requirements", {})
        .get(skill, {})
        .get(mode)
    )
    if not isinstance(requirement, dict):
        print(f"FAIL mode: unknown mode requirement {skill}.{mode}")
        return 1
    rows = capabilities.get("tools", []) if isinstance(capabilities, dict) else []
    available_tools = {
        row.get("name")
        for row in rows
        if isinstance(row, dict)
        and row.get("available") is True
        and isinstance(row.get("name"), str)
    }
    missing_tools = set(requirement["required_tools"]) - available_tools
    if missing_tools:
        missing_scopes = sorted(
            {
                scope
                for row in rows
                if isinstance(row, dict)
                and row.get("name") in missing_tools
                for scope in (
                    *(row.get("missing_oauth_scopes") or []),
                    *(
                        row.get("required_oauth_scopes") or []
                        if row.get("availability_reason") == "oauth_scope_required"
                        else []
                    ),
                )
                if isinstance(scope, str) and scope
            }
        )
        has_scope_reason = any(
            isinstance(row, dict)
            and row.get("name") in missing_tools
            and row.get("availability_reason") == "oauth_scope_required"
            for row in rows
        )
        scope_suffix = (
            f" (missing OAuth scopes: {', '.join(missing_scopes)} — reconnect GradientCIO to grant)"
            if missing_scopes
            else (
                " (OAuth scope required — reconnect GradientCIO to grant)"
                if has_scope_reason
                else ""
            )
        )
        print(
            f"FAIL mode: {skill}.{mode} missing required tools "
            + ", ".join(sorted(missing_tools))
            + scope_suffix
        )
        return 1
    required_probe_ids = requirement.get("required_probe_ids", [])
    required_capabilities = list(requirement.get("required_capabilities", []))
    if any(probe_by_id(contracts, pid).get("public_market_example_lookup") for pid in required_probe_ids):
        required_capabilities.append("publicMarketPortfolios")
    for capability in required_capabilities:
        if not capability_is_usable(capabilities, capability):
            print(f"FAIL mode: {skill}.{mode} requires usable {capability} access metadata")
            return 1
    if responses_dir is None:
        print(
            f"PASS mode {skill}.{mode} "
            f"({len(requirement['required_tools'])} required tools; "
            f"capability-only check, {len(required_probe_ids)} runtime probes unverified)"
        )
        return 0
    failed_probes = []
    fixture_not_ready = None
    for probe_id in required_probe_ids:
        probe = probe_by_id(contracts, probe_id)
        if probe is None:
            failed_probes.append(f"{probe_id}: unknown probe")
            continue
        if probe.get("pme_lookup"):
            try:
                commitment_id, cursor = scan_pme_exposure(contracts, probe, responses_dir)
            except ValueError as error:
                failed_probes.append(f"{probe_id}: {error}")
                continue
            if cursor is not None:
                failed_probes.append(f"{probe_id}: incomplete; follow next_cursor")
            elif commitment_id is None:
                fixture_not_ready = "no exposure returned pme_ready: true"
            continue
        response_path = responses_dir / f"{probe_id}.json"
        if not response_path.is_file():
            if fixture_not_ready and probe.get("args", {}).get("domain") == "private-markets-pme":
                continue
            if fixture_not_ready and probe["tool"] == "get_strategy_lab_private_markets_pme":
                continue
            failed_probes.append(f"{probe_id}: missing probe response")
            continue
        response = load(response_path)
        ok, message = _validate_probe_response(contracts, probe, response, responses_dir)
        if not ok:
            failed_probes.append(message)
        elif probe.get("public_market_example_lookup"):
            try:
                resolve_public_market_example(response)
            except FixtureNotReady as error:
                print(f"NOT RUN mode: {skill}.{mode}: {error}")
                return 2
    if failed_probes:
        print(
            f"FAIL mode: {skill}.{mode} failed required runtime probes: "
            + "; ".join(failed_probes)
        )
        return 1
    if fixture_not_ready:
        print(f"NOT RUN mode: {skill}.{mode}: {fixture_not_ready}")
        return 2
    print(
        f"PASS mode {skill}.{mode} "
        f"({len(requirement['required_tools'])} required tools, "
        f"{len(required_probe_ids)} runtime probes verified)"
    )
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] in {"--resolve-args", "--next-page"}:
        raise SystemExit(resolve_args(sys.argv))
    if len(sys.argv) > 1 and sys.argv[1] == "--validate-connector":
        raise SystemExit(validate_connector(sys.argv))
    if len(sys.argv) > 1 and sys.argv[1] == "--validate-mode":
        raise SystemExit(validate_mode(sys.argv))
    if len(sys.argv) not in (4, 6) or (len(sys.argv) == 6 and sys.argv[4] != "--responses-dir"):
        raise SystemExit(__doc__)
    import pathlib
    contracts_path = pathlib.Path(sys.argv[1])
    c = load(contracts_path); pid = sys.argv[2]; resp = load(sys.argv[3])
    public_tools, catalog_errors = load_and_validate_catalog(contracts_path)
    manifest_errors = catalog_errors + validate_manifest(c, public_tools)
    if manifest_errors:
        print(f"FAIL manifest: {'; '.join(manifest_errors)}")
        sys.exit(1)
    probe = probe_by_id(c, pid)
    if not probe:
        raise SystemExit(f"unknown probe {pid}")
    responses_dir = pathlib.Path(sys.argv[5]) if len(sys.argv) == 6 else pathlib.Path(sys.argv[3]).parent
    ok, message = _validate_probe_response(c, probe, resp, responses_dir)
    print(message)
    if not ok:
        sys.exit(1)

if __name__ == "__main__":
    main()
