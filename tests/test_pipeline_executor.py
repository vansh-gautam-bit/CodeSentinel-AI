
from pathlib import Path

from app.analysis.test_analyzer import analyze_test_source
from app.execution.pipeline_executor import run_full_pipeline

ROOT = Path(__file__).parent.parent

REQUIREMENT_PATH = (
    ROOT
    / "benchmarks"
    / "cases"
    / "001_budget_boundary"
    / "requirement.md"
)

FIXED_IMPLEMENTATION = (
    ROOT
    / "benchmarks"
    / "cases"
    / "001_budget_boundary"
    / "fixed.py"
)


def test_full_generation_and_execution_pipeline():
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

    result = run_full_pipeline(
        requirement_path=REQUIREMENT_PATH,
        implementation_analysis=implementation,
        test_analysis=test_analysis,
        implementation_file=FIXED_IMPLEMENTATION,
    )

    assert result["generation"]["generated_test_count"] == 2

    assert result["execution"]["total_runs"] == 1
    assert result["execution"]["passed"] == 1
    assert result["execution"]["failed"] == 0

    assert result["execution"]["status"] == "passed"
    assert result["overall_status"] == "completed"

        # Evaluation metrics
    assert result["execution"]["timed_out"] == 0

    assert result["execution"]["total_duration_seconds"] > 0
    assert result["execution"]["average_duration_seconds"] > 0

    # Individual execution report
    execution_result = result["execution"]["results"][0]

    assert execution_result["test_id"] == "candidate_001"
    assert execution_result["status"] == "passed"
    assert execution_result["timed_out"] is False
    assert execution_result["exit_code"] == 0

    assert execution_result["duration_seconds"] > 0
    assert execution_result["test_artifact_sha256"] is not None
