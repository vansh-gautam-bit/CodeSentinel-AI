
import pytest

from app.orchestration.analysis_adapter import build_generation_inputs


@pytest.fixture
def repository_analysis():
    return {
        "files": [
            {
                "path": "app/budget.py",
                "analysis": {
                    "functions": [
                        {
                            "name": "is_within_budget",
                            "arguments": ["amount", "budget"],
                        }
                    ],
                    "intent": [
                        {
                            "name": "is_within_budget",
                            "docstring": "Check whether an expense is within budget.",
                        }
                    ],
                },
            },
            {
                "path": "tests/test_budget.py",
                "analysis": {
                    "test_analysis": {
                        "tests": [
                            {
                                "name": "test_equal_budget",
                                "structured_assertions": [
                                    {
                                        "function": "is_within_budget",
                                        "arguments": [
                                            {"value": 100, "value_type": "literal"},
                                            {"value": 100, "value_type": "literal"},
                                        ],
                                        "operator": "is",
                                        "expected": {
                                            "value": True,
                                            "value_type": "literal",
                                        },
                                    }
                                ],
                                "function_calls": [
                                    {"name": "is_within_budget", "line": 5}
                                ],
                                "assertions": [],
                            }
                        ]
                    }
                },
            },
        ]
    }


def test_extracts_implementation_and_test_evidence(repository_analysis):
    result = build_generation_inputs(
        repository_analysis,
        "is_within_budget",
    )

    implementation = result["implementation_analysis"]["functions"][0]

    assert implementation["name"] == "is_within_budget"
    assert implementation["arguments"] == ["amount", "budget"]
    assert implementation["docstring"] == (
        "Check whether an expense is within budget."
    )

    assert result["implementation_file"] == "app/budget.py"

    tests = result["test_analysis"]["tests"]

    assert len(tests) == 1
    assert tests[0]["name"] == "test_equal_budget"
    assert tests[0]["structured_assertions"][0]["expected"]["value"] is True


def test_raises_error_when_implementation_is_missing(repository_analysis):
    with pytest.raises(ValueError, match="Implementation function not found"):
        build_generation_inputs(
            repository_analysis,
            "missing_function",
        )


def test_raises_error_when_implementation_is_ambiguous(repository_analysis):
    repository_analysis["files"].append({
        "path": "app/other_budget.py",
        "analysis": {
            "functions": [
                {
                    "name": "is_within_budget",
                    "arguments": ["amount", "budget"],
                }
            ],
            "intent": [],
        },
    })

    with pytest.raises(ValueError, match="Multiple implementations found"):
        build_generation_inputs(
            repository_analysis,
            "is_within_budget",
        )


def test_handles_missing_test_evidence(repository_analysis):
    repository_analysis["files"] = repository_analysis["files"][:1]

    result = build_generation_inputs(
        repository_analysis,
        "is_within_budget",
    )

    assert result["test_analysis"]["tests"] == []

def test_selects_explicit_preferred_implementation(repository_analysis):
    repository_analysis["files"].append({
        "path": "benchmarks/cases/001_budget_boundary/fixed.py",
        "analysis": {
            "functions": [{
                "name": "is_within_budget",
                "arguments": ["amount", "budget"],
            }],
            "intent": [],
        },
    })

    repository_analysis["files"].append({
        "path": "benchmarks/cases/001_budget_boundary/buggy.py",
        "analysis": {
            "functions": [{
                "name": "is_within_budget",
                "arguments": ["amount", "budget"],
            }],
            "intent": [],
        },
    })

    result = build_generation_inputs(
        repository_analysis,
        "is_within_budget",
        preferred_source_file=(
            "benchmarks/cases/001_budget_boundary/fixed.py"
        ),
    )

    assert result["implementation_file"] == (
        "benchmarks/cases/001_budget_boundary/fixed.py"
    )