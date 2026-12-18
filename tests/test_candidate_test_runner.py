
from pathlib import Path

from app.execution.candidate_test_runner import run_candidate_tests

FIXED_IMPLEMENTATION = (
    Path(__file__).parent.parent
    / "benchmarks"
    / "cases"
    / "001_budget_boundary"
    / "fixed.py"
)


def test_generated_tests_pass_against_fixed_implementation():
    generated_code = """
def test_below_budget():
    assert is_within_budget(50, 100) is True


def test_equal_budget():
    assert is_within_budget(100, 100) is True


def test_above_budget():
    assert is_within_budget(120, 100) is False
"""

    result = run_candidate_tests(
        FIXED_IMPLEMENTATION,
        generated_code,
    )

    assert result["status"] == "passed"
    assert result["exit_code"] == 0
    assert result["timed_out"] is False


def test_generated_tests_detect_incorrect_expectation():
    generated_code = """
def test_incorrect_expectation():
    assert is_within_budget(120, 100) is True
"""

    result = run_candidate_tests(
        FIXED_IMPLEMENTATION,
        generated_code,
    )

    assert result["status"] == "assertion_failure"
    assert result["exit_code"] != 0


def test_rejects_missing_implementation():
    try:
        run_candidate_tests(
            "missing_implementation.py",
            "def test_example(): pass",
        )
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected FileNotFoundError")
