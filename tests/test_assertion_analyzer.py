
from app.analysis.assertion_analyzer import analyze_assertions


def test_extracts_function_call_and_expected_value():
    source = """
def test_budget():
    assert is_within_budget(100, 100) is True
"""

    result = analyze_assertions(source)

    assert result["total_assertions"] == 1

    assertion = result["assertions"][0]

    assert assertion["function"] == "is_within_budget"
    assert [arg["value"] for arg in assertion["arguments"]] == [
        100,
        100,
    ]
    assert assertion["operator"] == "is"
    assert assertion["expected"]["value"] is True
    assert assertion["assertion_kind"] == "comparison"
    assert assertion["line"] == 3


def test_extracts_comparison_operator():
    source = """
def test_tax():
    assert calculate_tax(100) == 18
"""

    result = analyze_assertions(source)
    assertion = result["assertions"][0]

    assert assertion["function"] == "calculate_tax"
    assert assertion["operator"] == "=="
    assert assertion["expected"]["value"] == 18


def test_preserves_dynamic_arguments_without_evaluating():
    source = """
def test_budget(amount):
    assert is_within_budget(amount, 100) is True
"""

    result = analyze_assertions(source)
    assertion = result["assertions"][0]

    assert assertion["arguments"][0]["value"] is None
    assert assertion["arguments"][0]["value_type"] == "expression"
    assert assertion["arguments"][0]["expression"] == "amount"


def test_extracts_truthiness_assertion():
    source = """
def test_valid_input():
    assert validate_input("hello")
"""

    result = analyze_assertions(source)
    assertion = result["assertions"][0]

    assert assertion["function"] == "validate_input"
    assert assertion["operator"] == "truthy"
    assert assertion["assertion_kind"] == "truthiness"
    assert assertion["expected"]["value"] is True


def test_returns_empty_result_when_no_assertions_exist():
    source = """
def helper():
    return 10
"""

    result = analyze_assertions(source)

    assert result["total_assertions"] == 0
    assert result["assertions"] == []
