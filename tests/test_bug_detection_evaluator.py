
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


def test_generated_pipeline_evaluates_three_comparison_groups():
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

    generated_code = "\n\n".join(
        item["test_code"]
        for item in generation["generated_tests"]
    )

    result = evaluate_bug_detection(
        original_test_file=original_test_file,
        generated_test_code=generated_code,
        buggy_implementation=buggy_file,
        fixed_implementation=fixed_file,
    )

    comparisons = result["comparisons"]

    existing = comparisons["existing_tests"]
    generated = comparisons["generated_tests"]
    combined = comparisons["combined_tests"]

    assert existing is not None
    assert generated is not None
    assert combined is not None

    # Existing test should expose the budget boundary defect.
    assert existing["buggy"]["status"] == "assertion_failure"
    assert existing["fixed"]["status"] == "passed"
    assert existing["bug_detected"] is True

    # Generated tests are evaluated independently.
    assert generated["buggy"]["status"] == "passed"
    assert generated["fixed"]["status"] == "passed"
    assert generated["bug_detected"] is False

    # Combined artifact must also detect the defect.
    assert combined["bug_detected"] is True

    assert result["bug_detected"] is True
    assert result["detection_source"] == "original_tests"
    assert result["evaluation_status"] == "bug_detected"

    assert result["oracle_status"] == "pending_human_review"
    assert result["test_artifact_unchanged"] is True
