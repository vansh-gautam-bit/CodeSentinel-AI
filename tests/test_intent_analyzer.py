
from app.analysis.intent_analyzer import analyze_intent


def test_extracts_function_name():
    result = analyze_intent("def calculate():\n    return 10")

    assert result["functions"][0]["name"] == "calculate"


def test_extracts_parameters():
    source = """
def calculate_discount(price, percentage):
    return price * percentage / 100
"""
    result = analyze_intent(source)

    assert result["functions"][0]["parameters"] == [
        "price",
        "percentage",
    ]


def test_extracts_docstring():
    source = '''
def calculate_total(price):
    """Calculate the total price."""
    return price
'''
    result = analyze_intent(source)

    assert result["functions"][0]["docstring"] == (
        "Calculate the total price."
    )


def test_detects_return_statement():
    source = """
def calculate():
    return 100
"""
    result = analyze_intent(source)

    assert result["functions"][0]["has_return"] is True
    assert len(result["functions"][0]["return_lines"]) == 1


def test_detects_function_without_return():
    source = """
def display():
    print("Hello")
"""
    result = analyze_intent(source)

    assert result["functions"][0]["has_return"] is False


def test_detects_async_function():
    source = """
async def fetch_data():
    return "data"
"""
    result = analyze_intent(source)

    assert result["functions"][0]["is_async"] is True


def test_does_not_count_nested_function_returns():
    source = """
def outer():
    def inner():
        return 10
    print("Hello")
"""
    result = analyze_intent(source)

    outer = next(
        item for item in result["functions"]
        if item["name"] == "outer"
    )

    assert outer["has_return"] is False


def test_handles_empty_source():
    result = analyze_intent("")

    assert result["functions"] == []
