
from pathlib import Path

from app.analysis.test_analyzer import analyze_test_source
from app.generation.pipeline import run_generation_pipeline


def test_requirement_to_generated_tests_pipeline():
    requirement_path = (
        Path(__file__).parent.parent
        / "benchmarks"
        / "cases"
        / "001_budget_boundary"
        / "requirement.md"
    )

    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = """
def test_budget_boundary():
    assert is_within_budget(100, 100) is True
"""

    test_analysis = analyze_test_source(test_source)

    result = run_generation_pipeline(
        requirement_path=requirement_path,
        implementation_analysis=implementation,
        test_analysis=test_analysis,
    )

    assert result["requirement"]["requirement_id"] == "REQ-001"
    assert result["requirement"]["scenario_count"] == 3

    assert result["generated_test_count"] == 2
    assert result["status"] == "tests_generated"

    generated_code = result["generated_tests"][0]["test_code"]

    assert "is_within_budget(50, 100) is True" in generated_code
    assert "is_within_budget(120, 100) is False" in generated_code

    assert (
        result["requirement"]["oracle_status"]
        == "pending_human_review"
    )
