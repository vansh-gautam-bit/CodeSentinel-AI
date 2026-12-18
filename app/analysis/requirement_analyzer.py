import re
from pathlib import Path


def analyze_requirement_file(file_path: str | Path) -> dict:
    """
    Extract explicit boundary scenarios from a Markdown requirement.

    Only extracts rows from the Boundary Conditions table.
    Does not invent scenarios or expected behavior.
    """

    path = Path(file_path)
    content = path.read_text(encoding="utf-8")

    requirement_id_match = re.search(
        r"## Requirement ID\s*\n([^\n]+)",
        content,
    )

    target_function_match = re.search(
        r"## Target Function\s*\n([^\n]+)",
        content,
    )

    oracle_status_match = re.search(
        r"## Oracle Status\s*\n([^\n]+)",
        content,
    )

    requirement_id = (
        requirement_id_match.group(1).strip()
        if requirement_id_match
        else None
    )

    target_function = (
        target_function_match.group(1).strip()
        if target_function_match
        else None
    )

    oracle_status = (
        oracle_status_match.group(1).strip()
        if oracle_status_match
        else "unknown"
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

        # Skip Markdown table headers and separators.
        if len(columns) != 3:
            continue

        if columns[0].lower() == "expense":
            continue

        if all(
            re.fullmatch(r":?-+:?", column)
            for column in columns
        ):
            continue

        expense = re.fullmatch(r"-?\d+(?:\.\d+)?", columns[0])
        budget = re.fullmatch(r"-?\d+(?:\.\d+)?", columns[1])
        expected = columns[2].lower()

        if not expense or not budget:
            continue

        if expected not in {"true", "false"}:
            continue

        scenarios.append({
            "arguments": [
                float(expense.group())
                if "." in expense.group()
                else int(expense.group()),
                float(budget.group())
                if "." in budget.group()
                else int(budget.group()),
            ],
            "operator": "is",
            "expected": expected == "true",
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
