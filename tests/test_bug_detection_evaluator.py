
from pathlib import Path

from app.analysis.test_analyzer import analyze_test_source
from app.execution.bug_detection_evaluator import (
    evaluate_bug_detection,
)
from app.generation.pipeline import run_generation_pipeline

ROOT = Path(__file__).parent.parent

CASE_DIR = (
    ROOT / "benchmarks" / "cases" / "001_budget_boundary"
)


def test_generated_pipeline_detects_budget_boundary_bug():
    requirement_path = CASE_DIR / "requirement.md"
    original_test_file = CASE_DIR / "test_same_artifact.py"

    buggy_file = CASE_DIR / "buggy.py"
    fixed_file = CASE_DIR / "fixed.py"

    implementation = {
        "functions": [
            {
                "name": "is_within_budget",
                "arguments": ["expense", "budget"],
                "docstring": "Check whether an expense fits the budget.",
            }
        ]
    }

    test_source = original_test_file.read_text(encoding="utf-8")
    test_analysis = analyze_test_source(test_source)

    generation = run_generation_pipeline(
        requirement_path=requirement_path,
        implementation_analysis=implementation,
        test_analysis=test_analysis,
    )

    generated_code = generation["generated_tests"][0]["test_code"]

    result = evaluate_bug_detection(
        original_test_file=original_test_file,
        generated_test_code=generated_code,
        buggy_implementation=buggy_file,
        fixed_implementation=fixed_file,
    )

    assert result["buggy"]["status"] == "assertion_failure"
    assert result["fixed"]["status"] == "passed"

    assert result["bug_detected"] is True
    assert result["evaluation_status"] == "bug_detected"

    assert result["oracle_status"] == "pending_human_review"
    assert result["test_artifact_unchanged"] is True
