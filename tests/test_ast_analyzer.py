
from app.analysis.ast_analyzer import analyze_source


def test_extracts_imports():
    source = "import math"
    result = analyze_source(source)

    assert result["imports"][0]["module"] == "math"


def test_extracts_function_and_arguments():
    source = """
def calculate_total(price, tax):
    return price + tax
"""
    result = analyze_source(source)

    assert result["functions"][0]["name"] == "calculate_total"
    assert result["functions"][0]["arguments"] == ["price", "tax"]


def test_extracts_classes_and_methods():
    source = """
class Calculator:
    def multiply(self, a, b):
        return a * b
"""
    result = analyze_source(source)

    assert result["classes"][0]["name"] == "Calculator"
    assert result["classes"][0]["methods"] == ["multiply"]


def test_extracts_function_calls():
    source = """
def calculate():
    return sum([1, 2, 3])
"""
    result = analyze_source(source)

    assert "sum" in result["functions"][0]["calls"]


def test_empty_source():
    result = analyze_source("")

    assert result["functions"] == []
    assert result["classes"] == []
    assert result["imports"] == []
