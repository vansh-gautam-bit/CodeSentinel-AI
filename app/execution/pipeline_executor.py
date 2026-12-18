
from pathlib import Path

from app.execution.candidate_test_runner import run_candidate_tests
from app.generation.pipeline import run_generation_pipeline


def run_full_pipeline(
    requirement_path: str | Path,
    implementation_analysis: dict,
    test_analysis: dict,
    implementation_file: str | Path,
) -> dict:
    """
    Run requirement analysis, coverage detection,
    candidate test generation, and test execution.

    Generated tests are executed against a copied implementation.
    """

    # Stage 1: Generate candidate tests.
    generation_result = run_generation_pipeline(
        requirement_path=requirement_path,
        implementation_analysis=implementation_analysis,
        test_analysis=test_analysis,
    )

    execution_results = []

    # Stage 2: Execute generated tests.
    for generated in generation_result["generated_tests"]:
        execution = run_candidate_tests(
            implementation_file=implementation_file,
            generated_test_code=generated["test_code"],
        )

        execution_results.append(execution)

    passed = sum(
        result["status"] == "passed"
        for result in execution_results
    )

    failed = sum(
        result["status"] != "passed"
        for result in execution_results
    )

    return {
        "generation": generation_result,
        "execution": {
            "total_runs": len(execution_results),
            "passed": passed,
            "failed": failed,
            "results": execution_results,
            "status": (
                "passed"
                if execution_results and failed == 0
                else "failed"
                if execution_results
                else "no_tests_generated"
            ),
        },
        "overall_status": (
            "completed"
            if execution_results and failed == 0
            else "execution_failed"
            if execution_results
            else "no_tests_generated"
        ),
    }
