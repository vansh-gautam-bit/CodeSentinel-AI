from pathlib import Path

from app.analysis.requirement_analyzer import (
    analyze_requirement_file,
)
from app.analysis.test_analyzer import analyze_test_source
from app.generation.context_builder import build_function_context


def test_requirement_to_coverage_analysis_pipeline():
    requirement_path = (
        Path(__file__).parent.parent
        / "benchmarks"
        / "cases"
        / "001_budget_boundary"
        / "requirement.md"
    )

    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = """
def test_budget_boundary():
    assert is_within_budget(100, 100) is True
"""

    test_analysis = analyze_test_source(test_source)

    requirement = analyze_requirement_file(requirement_path)

    result = build_function_context(
        implementation,
        test_analysis,
        candidate_cases=requirement["candidate_cases"],
    )

    context = result["functions"][0]
    coverage = context["coverage_analysis"]

    assert requirement["scenario_count"] == 3
    assert coverage["candidate_count"] == 3
    assert coverage["covered_count"] == 1
    assert coverage["gap_count"] == 2

    assert coverage["status"] == "candidate_gaps_found"

    assert requirement["oracle_status"] == "pending_human_review"


def test_context_builder_includes_structured_assertion_evidence():
    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = """
def test_budget_boundary():
    assert is_within_budget(100, 100) is True
"""

    test_analysis = analyze_test_source(test_source)

    result = build_function_context(
        implementation,
        test_analysis,
    )

    context = result["functions"][0]
    test = context["existing_tests"][0]

    assert test["test_name"] == "test_budget_boundary"

    assert len(test["structured_assertions"]) == 1

    assertion = test["structured_assertions"][0]

    assert assertion["function"] == "is_within_budget"
    assert assertion["operator"] == "is"
    assert assertion["expected"]["value"] is True

    assert [
        argument["value"]
        for argument in assertion["arguments"]
    ] == [100, 100]


def test_context_builder_matches_test_to_implementation():
    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_analysis = {
        "tests": [
            {
                "name": "test_expense_equal_to_budget",
                "function_calls": [
                    {"name": "is_within_budget", "line": 5}
                ],
                "assertions": [
                    {
                        "expression": (
                            "is_within_budget(100, 100) is True"
                        )
                    }
                ],
            }
        ]
    }

    result = build_function_context(
        implementation,
        test_analysis,
    )

    assert result["total_functions"] == 1

    context = result["functions"][0]

    assert context["function"] == "is_within_budget"
    assert context["parameters"] == ["expense", "budget"]
    assert len(context["existing_tests"]) == 1
    assert (
        context["evidence_status"]
        == "existing_test_evidence"
    )


def test_context_builder_identifies_missing_test_evidence():
    implementation = {
        "functions": [
            {
                "name": "calculate_tax",
                "arguments": ["amount"],
                "docstring": None,
            }
        ]
    }

    result = build_function_context(
        implementation,
        {"tests": []},
    )

    context = result["functions"][0]

    assert context["existing_tests"] == []
    assert (
        context["evidence_status"]
        == "no_matching_test_evidence"
    )


def test_context_builder_includes_coverage_gap_analysis():
    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = """
def test_budget_boundary():
    assert is_within_budget(100, 100) is True
"""

    test_analysis = analyze_test_source(test_source)

    candidate_cases = {
        "is_within_budget": [
            {
                "name": "equal_to_budget",
                "arguments": [100, 100],
                "operator": "is",
                "expected": True,
            },
            {
                "name": "expense_exceeds_budget",
                "arguments": [120, 100],
                "operator": "is",
                "expected": False,
            },
        ]
    }

    result = build_function_context(
        implementation,
        test_analysis,
        candidate_cases=candidate_cases,
    )

    context = result["functions"][0]
    coverage = context["coverage_analysis"]

    assert coverage["candidate_count"] == 2
    assert coverage["covered_count"] == 1
    assert coverage["gap_count"] == 1

    assert coverage["covered_cases"][0]["name"] == (
        "equal_to_budget"
    )

    assert coverage["candidate_gaps"][0]["name"] == (
        "expense_exceeds_budget"
    )

    assert coverage["status"] == "candidate_gaps_found"

