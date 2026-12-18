
from app.generation.test_generator import generate_candidate_tests


def test_generates_candidate_tests_from_coverage_gaps():
    gaps = [
        {
            "arguments": [50, 100],
            "operator": "is",
            "expected": True,
        },
        {
            "arguments": [120, 100],
            "operator": "is",
            "expected": False,
        },
    ]

    result = generate_candidate_tests(
        "is_within_budget",
        gaps,
    )

    assert result["generated_count"] == 2
    assert "is_within_budget(50, 100) is True" in result["test_code"]
    assert "is_within_budget(120, 100) is False" in result["test_code"]
    assert result["status"] == "tests_generated"


def test_returns_empty_result_when_no_gaps_exist():
    result = generate_candidate_tests(
        "is_within_budget",
        [],
    )

    assert result["generated_count"] == 0
    assert result["status"] == "no_candidate_gaps"


def test_rejects_invalid_function_name():
    try:
        generate_candidate_tests(
            "invalid-function",
            [],
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")
