
from app.analysis.evidence_correlator import correlate_evidence


def test_matches_test_call_with_implementation_function():
    implementation = {
        "functions": [
            {"name": "is_within_budget"},
        ]
    }

    tests = {
        "tests": [
            {
                "name": "test_budget",
                "function_calls": [
                    {"name": "is_within_budget", "line": 5},
                ],
                "assertions": [
                    {
                        "line": 5,
                        "expression": "is_within_budget(100, 100) is True",
                    }
                ],
            }
        ]
    }

    result = correlate_evidence(implementation, tests)

    assert result["matched_count"] == 1
    assert result["matched_evidence"][0][
        "implementation_function"
    ] == "is_within_budget"


def test_preserves_assertion_evidence():
    implementation = {
        "functions": [{"name": "calculate_total"}]
    }

    tests = {
        "tests": [
            {
                "name": "test_total",
                "function_calls": [
                    {"name": "calculate_total", "line": 4},
                ],
                "assertions": [
                    {"line": 4, "expression": "calculate_total(10) == 10"}
                ],
            }
        ]
    }

    result = correlate_evidence(implementation, tests)

    evidence = result["matched_evidence"][0]

    assert evidence["assertions"][0]["expression"] == (
        "calculate_total(10) == 10"
    )


def test_identifies_unmatched_calls():
    implementation = {
        "functions": [{"name": "calculate_total"}]
    }

    tests = {
        "tests": [
            {
                "name": "test_total",
                "function_calls": [
                    {"name": "print", "line": 3},
                ],
                "assertions": [],
            }
        ]
    }

    result = correlate_evidence(implementation, tests)

    assert result["matched_count"] == 0
    assert result["unmatched_count"] == 1
    assert result["unmatched_calls"][0]["function"] == "print"


def test_handles_multiple_implementation_matches():
    implementation = {
        "functions": [
            {"name": "calculate_tax"},
            {"name": "calculate_total"},
        ]
    }

    tests = {
        "tests": [
            {
                "name": "test_total",
                "function_calls": [
                    {"name": "calculate_tax", "line": 3},
                    {"name": "calculate_total", "line": 4},
                ],
                "assertions": [],
            }
        ]
    }

    result = correlate_evidence(implementation, tests)

    assert result["matched_count"] == 2


def test_handles_empty_test_analysis():
    implementation = {
        "functions": [{"name": "calculate_total"}]
    }

    result = correlate_evidence(
        implementation,
        {"tests": []},
    )

    assert result["matched_count"] == 0
    assert result["unmatched_count"] == 0


def test_handles_empty_implementation_analysis():
    tests = {
        "tests": [
            {
                "name": "test_total",
                "function_calls": [
                    {"name": "calculate_total", "line": 3},
                ],
                "assertions": [],
            }
        ]
    }

    result = correlate_evidence(
        {"functions": []},
        tests,
    )

    assert result["matched_count"] == 0
    assert result["unmatched_count"] == 1
