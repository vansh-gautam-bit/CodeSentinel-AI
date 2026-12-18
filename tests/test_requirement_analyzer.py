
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
