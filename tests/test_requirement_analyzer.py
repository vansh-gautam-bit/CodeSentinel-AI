
from pathlib import Path

from app.analysis.requirement_analyzer import (
    analyze_requirement_file,
)

REQUIREMENT_PATH = (
    Path(__file__).parent.parent
    / "benchmarks"
    / "cases"
    / "001_budget_boundary"
    / "requirement.md"
)


def test_extracts_requirement_metadata():
    result = analyze_requirement_file(REQUIREMENT_PATH)

    assert result["requirement_id"] == "REQ-001"
    assert result["target_function"] == (
        "is_within_budget(expense, budget)"
    )
    assert result["oracle_status"] == "pending_human_review"


def test_extracts_all_boundary_scenarios():
    result = analyze_requirement_file(REQUIREMENT_PATH)

    scenarios = result["candidate_cases"][
        "is_within_budget(expense, budget)"
    ]

    assert len(scenarios) == 3

    assert scenarios[0]["arguments"] == [50, 100]
    assert scenarios[0]["expected"] is True

    assert scenarios[1]["arguments"] == [100, 100]
    assert scenarios[1]["expected"] is True

    assert scenarios[2]["arguments"] == [120, 100]
    assert scenarios[2]["expected"] is False


def test_preserves_requirement_source():
    result = analyze_requirement_file(REQUIREMENT_PATH)

    scenarios = result["candidate_cases"][
        "is_within_budget(expense, budget)"
    ]

    assert all(
        scenario["source"].endswith("requirement.md")
        for scenario in scenarios
    )


def test_reports_scenario_extraction_status():
    result = analyze_requirement_file(REQUIREMENT_PATH)

    assert result["scenario_count"] == 3
    assert result["status"] == "scenarios_extracted"


def test_extracts_boolean_boundary_scenarios(tmp_path):
    requirement = tmp_path / "boolean_requirement.md"

    requirement.write_text(
        """# Requirement: Access Permission

## Requirement ID
REQ-004

## Boundary Conditions

| Is Admin | Is Owner | Expected |
|---|---|---|
| True | False | True |
| False | True | True |
| False | False | False |

## Target Function
has_access(is_admin, is_owner)

## Oracle Status
pending_human_review
""",
        encoding="utf-8",
    )

    result = analyze_requirement_file(requirement)

    scenarios = result["candidate_cases"][
        "has_access(is_admin, is_owner)"
    ]

    assert len(scenarios) == 3
    assert scenarios[0]["arguments"] == [True, False]
    assert scenarios[0]["expected"] is True
    assert scenarios[1]["arguments"] == [False, True]
    assert scenarios[2]["arguments"] == [False, False]
    assert scenarios[2]["expected"] is False


def test_ignores_invalid_boolean_table_rows(tmp_path):
    requirement = tmp_path / "invalid_requirement.md"

    requirement.write_text(
        """## Requirement ID
REQ-INVALID

## Boundary Conditions

| Is Admin | Is Owner | Expected |
|---|---|---|
| True | False | True |
| Maybe | False | True |
| False | False | Unknown |

## Target Function
has_access(is_admin, is_owner)
""",
        encoding="utf-8",
    )

    result = analyze_requirement_file(requirement)

    assert result["scenario_count"] == 1


def test_extracts_none_boundary_scenarios(tmp_path):
    requirement = tmp_path / "none_requirement.md"

    requirement.write_text(
        """## Requirement ID
REQ-005

## Target Function
get_discount(price, discount_rate)

## Boundary Conditions

| Price | Discount Rate | Expected |
|---|---|---|
| None | 0.10 | 0 |
| 100 | 0.10 | 10 |
| 200 | 0.20 | 40 |

## Oracle Status
pending_human_review
""",
        encoding="utf-8",
    )

    result = analyze_requirement_file(requirement)

    scenarios = result["candidate_cases"][
        "get_discount(price, discount_rate)"
    ]

    assert len(scenarios) == 3
    assert scenarios[0]["arguments"] == [None, 0.1]
    assert scenarios[0]["expected"] == 0
    assert scenarios[1]["arguments"] == [100, 0.1]
    assert scenarios[1]["expected"] == 10


def test_none_is_not_treated_as_invalid_value(tmp_path):
    requirement = tmp_path / "none_validity.md"

    requirement.write_text(
        """## Requirement ID
REQ-005B

## Target Function
get_discount(price, discount_rate)

## Boundary Conditions

| Price | Discount Rate | Expected |
|---|---|---|
| None | 0.10 | 0 |
| Invalid | 0.10 | 0 |

""",
        encoding="utf-8",
    )

    result = analyze_requirement_file(requirement)

    assert result["scenario_count"] == 1
    assert result["candidate_cases"][
        "get_discount(price, discount_rate)"
    ][0]["arguments"] == [None, 0.1]
