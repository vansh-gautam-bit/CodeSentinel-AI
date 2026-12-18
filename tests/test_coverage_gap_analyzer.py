from app.analysis.coverage_gap_analyzer import detect_coverage_gaps


def test_detects_untested_boundary_cases():
    test_analysis = {
        "tests": [
            {
                "name": "test_budget_equal",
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
            }
        ]
    }

    candidates = [
        {
            "name": "below_budget",
            "arguments": [50, 100],
            "operator": "is",
            "expected": True,
        },
        {
            "name": "equal_budget",
            "arguments": [100, 100],
            "operator": "is",
            "expected": True,
        },
        {
            "name": "above_budget",
            "arguments": [120, 100],
            "operator": "is",
            "expected": False,
        },
    ]

    result = detect_coverage_gaps(
        "is_within_budget",
        candidates,
        test_analysis,
    )

    assert result["covered_count"] == 1
    assert result["gap_count"] == 2

    gap_names = [
        case["name"]
        for case in result["candidate_gaps"]
    ]

    assert "below_budget" in gap_names
    assert "above_budget" in gap_names


def test_reports_complete_when_all_candidates_are_tested():
    test_analysis = {
        "tests": [
            {
                "name": "test_budget_equal",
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
            }
        ]
    }

    candidates = [
        {
            "name": "equal_budget",
            "arguments": [100, 100],
            "operator": "is",
            "expected": True,
        }
    ]

    result = detect_coverage_gaps(
        "is_within_budget",
        candidates,
        test_analysis,
    )

    assert result["covered_count"] == 1
    assert result["gap_count"] == 0
    assert result["status"] == "complete"


def test_ignores_dynamic_test_arguments():
    test_analysis = {
        "tests": [
            {
                "name": "test_dynamic_budget",
                "structured_assertions": [
                    {
                        "function": "is_within_budget",
                        "arguments": [
                            {
                                "value": None,
                                "value_type": "expression",
                                "expression": "expense",
                            },
                            {"value": 100, "value_type": "literal"},
                        ],
                        "operator": "is",
                        "expected": {
                            "value": True,
                            "value_type": "literal",
                        },
                    }
                ],
            }
        ]
    }

    candidates = [
        {
            "name": "equal_budget",
            "arguments": [100, 100],
            "operator": "is",
            "expected": True,
        }
    ]

    result = detect_coverage_gaps(
        "is_within_budget",
        candidates,
        test_analysis,
    )

    assert result["covered_count"] == 0
    assert result["gap_count"] == 1
