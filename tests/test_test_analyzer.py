
from app.analysis.test_analyzer import analyze_test_source


def test_detects_test_function():
    source = """
def test_addition():
    assert 2 + 2 == 4
"""
    result = analyze_test_source(source)

    assert result["total_tests"] == 1
    assert result["tests"][0]["name"] == "test_addition"


def test_extracts_assertion():
    source = """
def test_budget():
    assert is_within_budget(100, 100) is True
"""
    result = analyze_test_source(source)

    assertions = result["tests"][0]["assertions"]

    assert len(assertions) == 1
    assert "is_within_budget(100, 100)" in assertions[0]["expression"]


def test_extracts_function_calls():
    source = """
def test_total():
    result = calculate_total(100)
    assert result == 100
"""
    result = analyze_test_source(source)

    calls = result["tests"][0]["function_calls"]
    call_names = [call["name"] for call in calls]

    assert "calculate_total" in call_names


def test_ignores_non_test_functions():
    source = """
def helper():
    return 10

def test_calculation():
    assert helper() == 10
"""
    result = analyze_test_source(source)

    assert result["total_tests"] == 1
    assert result["tests"][0]["name"] == "test_calculation"


def test_handles_multiple_tests():
    source = """
def test_first():
    assert 1 == 1

def test_second():
    assert 2 == 2
"""
    result = analyze_test_source(source)

    assert result["total_tests"] == 2


def test_handles_no_tests():
    result = analyze_test_source("x = 10")

    assert result["total_tests"] == 0
    assert result["tests"] == []


def test_handles_empty_source():
    result = analyze_test_source("")

    assert result["total_tests"] == 0


def test_detects_async_test():
    source = """
async def test_fetch_data():
    assert True
"""
    result = analyze_test_source(source)

    assert result["tests"][0]["is_async"] is True
