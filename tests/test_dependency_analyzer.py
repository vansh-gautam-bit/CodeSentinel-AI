
from app.analysis.dependency_analyzer import analyze_dependencies


def test_detects_direct_function_call():
    source = """
def calculate_tax(amount):
    return amount * 0.18

def calculate_total(amount):
    return amount + calculate_tax(amount)
"""

    result = analyze_dependencies(source)

    assert result["dependencies"][1]["calls"] == ["calculate_tax"]


def test_detects_multiple_dependencies():
    source = """
def first():
    return 1

def second():
    return 2

def combined():
    return first() + second()
"""

    result = analyze_dependencies(source)

    assert result["dependencies"][2]["calls"] == ["first", "second"]


def test_ignores_external_function_calls():
    source = """
def display():
    print("Hello")
"""

    result = analyze_dependencies(source)

    assert result["dependencies"][0]["calls"] == []


def test_handles_no_dependencies():
    source = """
def calculate():
    return 100
"""

    result = analyze_dependencies(source)

    assert result["dependencies"] == [
        {"function": "calculate", "calls": []}
    ]


def test_handles_empty_source():
    result = analyze_dependencies("")

    assert result["dependencies"] == []
