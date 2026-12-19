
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
    Run requirement analysis, candidate test generation,
    and execution with structured evaluation metrics.
    """

    generation_result = run_generation_pipeline(
        requirement_path=requirement_path,
        implementation_analysis=implementation_analysis,
        test_analysis=test_analysis,
    )

    execution_results = []

    for index, generated in enumerate(
        generation_result["generated_tests"],
        start=1,
    ):
        execution = run_candidate_tests(
            implementation_file=implementation_file,
            generated_test_code=generated["test_code"],
        )

        execution_results.append(
            {
                "test_id": f"candidate_{index:03d}",
                "function": generated.get("function"),
                "status": execution["status"],
                "duration_seconds": execution["duration_seconds"],
                "timed_out": execution["timed_out"],
                "exit_code": execution["exit_code"],
                "test_artifact_sha256": execution.get(
                    "test_artifact_sha256"
                ),
                "output": execution["output"],
            }
        )

    total_runs = len(execution_results)

    passed = sum(
        result["status"] == "passed"
        for result in execution_results
    )

    failed = total_runs - passed

    total_duration = round(
        sum(
            result["duration_seconds"]
            for result in execution_results
        ),
        4,
    )

    average_duration = (
        round(total_duration / total_runs, 4)
        if total_runs
        else 0.0
    )

    timed_out = sum(
        result["timed_out"]
        for result in execution_results
    )

    execution_status = (
        "passed"
        if total_runs and failed == 0
        else "failed"
        if total_runs
        else "no_tests_generated"
    )

    return {
        "generation": generation_result,
        "execution": {
            "total_runs": total_runs,
            "passed": passed,
            "failed": failed,
            "timed_out": timed_out,
            "total_duration_seconds": total_duration,
            "average_duration_seconds": average_duration,
            "results": execution_results,
            "status": execution_status,
        },
        "overall_status": (
            "completed"
            if total_runs and failed == 0
            else "execution_failed"
            if total_runs
            else "no_tests_generated"
        ),
    }
