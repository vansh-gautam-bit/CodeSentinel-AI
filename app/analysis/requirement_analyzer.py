
import re
from pathlib import Path


def _parse_value(value: str):
    """Parse numeric and boolean requirement values."""
    normalized = value.strip().lower()

    if normalized == "true":
        return True

    if normalized == "false":
        return False

    if re.fullmatch(r"-?\d+(?:\.\d+)?", normalized):
        return (
            float(normalized)
            if "." in normalized
            else int(normalized)
        )

    return None


def analyze_requirement_file(file_path: str | Path) -> dict:
    """
    Extract explicit scenarios from a Markdown Boundary Conditions table.

    Supports numeric and boolean arguments.
    Does not invent scenarios or expected behavior.
    """
    path = Path(file_path)
    content = path.read_text(encoding="utf-8")

    requirement_id_match = re.search(
        r"## Requirement ID\s*\n([^\n]+)", content
    )
    target_function_match = re.search(
        r"## Target Function\s*\n([^\n]+)", content
    )
    oracle_status_match = re.search(
        r"## Oracle Status\s*\n([^\n]+)", content
    )

    requirement_id = (
        requirement_id_match.group(1).strip()
        if requirement_id_match else None
    )
    target_function = (
        target_function_match.group(1).strip()
        if target_function_match else None
    )
    oracle_status = (
        oracle_status_match.group(1).strip()
        if oracle_status_match else "unknown"
    )

    scenarios = []
    in_boundary_table = False

    for line in content.splitlines():
        stripped = line.strip()

        if stripped == "## Boundary Conditions":
            in_boundary_table = True
            continue

        if in_boundary_table and stripped.startswith("## "):
            break

        if not in_boundary_table or not stripped.startswith("|"):
            continue

        columns = [
            column.strip()
            for column in stripped.strip("|").split("|")
        ]

        if len(columns) != 3:
            continue

        if all(re.fullmatch(r":?-+:?", c) for c in columns):
            continue

        first = _parse_value(columns[0])
        second = _parse_value(columns[1])
        expected = _parse_value(columns[2])

        if first is None or second is None:
            continue

        if not isinstance(expected, bool):
            continue

        scenarios.append({
            "arguments": [first, second],
            "operator": "is",
            "expected": expected,
            "source": str(path),
        })

    return {
        "requirement_id": requirement_id,
        "target_function": target_function,
        "oracle_status": oracle_status,
        "scenario_count": len(scenarios),
        "candidate_cases": {
            target_function: scenarios
        } if target_function else {},
        "status": (
            "scenarios_extracted"
            if scenarios
            else "no_scenarios_found"
        ),
    }
