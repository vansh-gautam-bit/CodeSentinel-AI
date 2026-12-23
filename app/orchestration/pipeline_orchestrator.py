
from pathlib import Path

from app.analysis.requirement_analyzer import analyze_requirement_file
from app.execution.bug_detection_evaluator import evaluate_bug_detection
from app.execution.pipeline_executor import run_full_pipeline
from app.execution.report_writer import save_experiment_report
from app.orchestration.analysis_adapter import build_generation_inputs
from app.orchestration.repository_analyzer import analyze_repository


def run_repository_pipeline(
    repo_path: str | Path,
    requirement_path: str | Path,
    output_path: str | Path,
    experiment_id: str,
) -> dict:
    """Run repository analysis, generation, execution and bug evaluation."""

    repo_root = Path(repo_path).resolve()
    requirement_file = Path(requirement_path).resolve()

    requirement = analyze_requirement_file(requirement_file)
    target_function = requirement["target_function"]

    if not target_function:
        raise ValueError(
            "Requirement file does not specify a target function."
        )

    repository_analysis = analyze_repository(str(repo_root))

    preferred_implementation = requirement_file.parent / "fixed.py"
    preferred_source_file = None

    if preferred_implementation.is_file():
        preferred_source_file = (
            preferred_implementation.relative_to(repo_root).as_posix()
        )

    inputs = build_generation_inputs(
        repository_analysis=repository_analysis,
        target_function=target_function,
        preferred_source_file=preferred_source_file,
    )

    implementation_file = (
        repo_root / inputs["implementation_file"]
    ).resolve()

    pipeline_result = run_full_pipeline(
        requirement_path=requirement_file,
        implementation_analysis=inputs["implementation_analysis"],
        test_analysis=inputs["test_analysis"],
        implementation_file=implementation_file,
    )

    benchmark_dir = requirement_file.parent
    original_test_file = benchmark_dir / "test_same_artifact.py"
    buggy_implementation = benchmark_dir / "buggy.py"
    fixed_implementation = benchmark_dir / "fixed.py"

    bug_detection_results = []

    benchmark_files_exist = all(
        path.is_file()
        for path in (
            original_test_file,
            buggy_implementation,
            fixed_implementation,
        )
    )

    if benchmark_files_exist:
        # Evaluate the original test artifact independently.
        original_evaluation = evaluate_bug_detection(
            original_test_file=original_test_file,
            generated_test_code="",
            buggy_implementation=buggy_implementation,
            fixed_implementation=fixed_implementation,
        )

        bug_detection_results.append({
            "test_id": "original_artifact",
            **original_evaluation,
        })

        # Evaluate each generated candidate together with the original tests.
        for index, generated in enumerate(
            pipeline_result["generation"]["generated_tests"],
            start=1,
        ):
            evaluation = evaluate_bug_detection(
                original_test_file=original_test_file,
                generated_test_code=generated["test_code"],
                buggy_implementation=buggy_implementation,
                fixed_implementation=fixed_implementation,
            )

            bug_detection_results.append({
                "test_id": f"candidate_{index:03d}",
                **evaluation,
            })

        original_detected = original_evaluation["bug_detected"]

        generated_candidate_results = [
            result
            for result in bug_detection_results
            if result["test_id"].startswith("candidate_")
        ]

        combined_candidate_detected = any(
            result["bug_detected"]
            for result in generated_candidate_results
        )

        # Attribute detection conservatively:
        # generated tests receive credit only when the original artifact
        # did not detect the bug but a combined candidate artifact did.
        if original_detected:
            detection_source = "original_tests"
        elif combined_candidate_detected:
            detection_source = "generated_tests"
        else:
            detection_source = "not_detected"

        detected_count = sum(
            result["bug_detected"]
            for result in bug_detection_results
        )

        integrity_verified = all(
            result["test_artifact_unchanged"]
            for result in bug_detection_results
        )

        bug_detection = {
            "status": (
                "bug_detected"
                if detection_source != "not_detected"
                else "bug_not_detected"
            ),
            "detected_count": detected_count,
            "evaluated_count": len(bug_detection_results),
            "original_artifact_bug_detected": original_detected,
            "generated_candidate_bug_detected": (
                combined_candidate_detected
            ),
            "detection_source": detection_source,
            "results": bug_detection_results,
            "oracle_status": "pending_human_review",
        }

        integrity = {
            "status": (
                "verified"
                if bug_detection_results and integrity_verified
                else "failed"
            ),
        }

    else:
        bug_detection = {
            "status": "not_evaluated",
            "reason": "Required benchmark files were not found.",
        }
        integrity = {"status": "not_provided"}

    report_result = save_experiment_report(
        pipeline_result=pipeline_result,
        output_path=output_path,
        experiment_id=experiment_id,
        requirement_evidence={
            "requirement_id": requirement["requirement_id"],
            "target_function": target_function,
            "oracle_status": requirement["oracle_status"],
            "scenario_count": requirement["scenario_count"],
        },
        bug_detection=bug_detection,
        integrity=integrity,
    )

    return {
        "repository_analysis": {
            "total_files": repository_analysis["total_files"],
            "analyzed_files": repository_analysis["analyzed_files"],
            "failed_files": repository_analysis["failed_files"],
        },
        "pipeline": pipeline_result,
        "bug_detection": bug_detection,
        "integrity": integrity,
        "report": report_result,
    }
