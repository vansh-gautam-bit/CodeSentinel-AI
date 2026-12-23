
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from app.orchestration.pipeline_orchestrator import run_repository_pipeline  # noqa: E402


def run_benchmark_suite() -> dict:
    benchmark_root = ROOT / "benchmarks" / "cases"
    results_dir = ROOT / "benchmarks" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    benchmark_dirs = sorted(
        path for path in benchmark_root.iterdir()
        if path.is_dir() and (path / "requirement.md").is_file()
    )

    results = []

    for benchmark_dir in benchmark_dirs:
        match = re.match(r"^(\d+)_", benchmark_dir.name)

        if not match:
            print(f"Skipping invalid benchmark name: {benchmark_dir.name}")
            continue

        experiment_id = f"experiment_{int(match.group(1)):03d}"
        report_path = results_dir / f"{experiment_id}.json"

        print(f"\nRunning {benchmark_dir.name}...")

        try:
            result = run_repository_pipeline(
                repo_path=ROOT,
                requirement_path=benchmark_dir / "requirement.md",
                output_path=report_path,
                experiment_id=experiment_id,
            )

            detection = result["bug_detection"]
            integrity = result["integrity"]

            item = {
                "benchmark": benchmark_dir.name,
                "experiment_id": experiment_id,
                "bug_detection_status": detection["status"],
                "detected_count": detection.get("detected_count", 0),
                "evaluated_count": detection.get("evaluated_count", 0),
                "original_artifact_bug_detected": detection.get(
                    "original_artifact_bug_detected"
                ),
                "generated_candidate_bug_detected": detection.get(
                    "generated_candidate_bug_detected"
                ),
                "detection_source": detection.get(
                    "detection_source",
                    "not_available",
                ),
                "integrity_status": integrity["status"],
                "execution_status": result["pipeline"]["execution"]["status"],
                "report_path": str(report_path.relative_to(ROOT)),
            }

            print(
                f"  Detection: {item['bug_detection_status']} | "
                f"Source: {item['detection_source']} | "
                f"Integrity: {item['integrity_status']}"
            )

        except Exception as exc:
            item = {
                "benchmark": benchmark_dir.name,
                "experiment_id": experiment_id,
                "bug_detection_status": "error",
                "detection_source": "not_available",
                "integrity_status": "not_verified",
                "error": str(exc),
            }

            print(f"  ERROR: {exc}")

        results.append(item)

    evaluated = [
        item for item in results
        if item.get("evaluated_count", 0) > 0
    ]

    detected = sum(
        item["bug_detection_status"] == "bug_detected"
        for item in evaluated
    )

    integrity_verified = sum(
        item["integrity_status"] == "verified"
        for item in evaluated
    )

    original_test_detections = sum(
        item.get("detection_source") == "original_tests"
        for item in evaluated
    )

    generated_test_detections = sum(
        item.get("detection_source") == "generated_tests"
        for item in evaluated
    )

    missed_bugs = sum(
        item.get("detection_source") == "not_detected"
        for item in evaluated
    )

    total = len(evaluated)

    summary = {
        "suite_id": "codesentinel_multi_benchmark_evaluation",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "benchmarks_discovered": len(benchmark_dirs),
            "benchmarks_evaluated": total,
            "bugs_detected": detected,
            "bugs_not_detected": missed_bugs,
            "detection_rate": (
                round(detected / total, 4) if total else None
            ),
            "original_test_detections": original_test_detections,
            "incremental_generated_test_detections": (
                generated_test_detections
            ),
            "missed_bugs": missed_bugs,
            "integrity_verified": integrity_verified,
            "integrity_rate": (
                round(integrity_verified / total, 4) if total else None
            ),
        },
        "results": results,
        "limitations": [
            "Synthetic benchmark results only.",
            "Human oracle review remains pending.",
            "Generated-test attribution is incremental: a generated "
            "candidate receives credit only when the original artifact "
            "did not detect the bug.",
            "Candidate evaluations combine original tests with generated "
            "tests; they do not establish standalone generated-test "
            "detection.",
            "False-positive and false-negative rates require "
            "independently adjudicated labels.",
            "Results do not establish general-purpose detection accuracy.",
        ],
    }

    summary_path = results_dir / "benchmark_suite_summary.json"

    summary_path.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8",
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Benchmarks evaluated: {total}")
    print(f"Bugs detected: {detected}")
    print(f"Detection rate: {summary['metrics']['detection_rate']}")
    print(f"Original-test detections: {original_test_detections}")
    print(f"Incremental generated-test detections: {generated_test_detections}")
    print(f"Missed bugs: {missed_bugs}")
    print(f"Integrity verified: {integrity_verified}")
    print(f"Summary saved: {summary_path}")

    return summary


if __name__ == "__main__":
    run_benchmark_suite()


def calculate_suite_metrics(
    results: list[dict],
    benchmarks_discovered: int,
) -> dict:
    """Calculate aggregate benchmark detection and integrity metrics."""

    evaluated = [
        item for item in results
        if item.get("evaluated_count", 0) > 0
    ]

    detected = sum(
        item["bug_detection_status"] == "bug_detected"
        for item in evaluated
    )

    original_test_detections = sum(
        item.get("detection_source") == "original_tests"
        for item in evaluated
    )

    generated_test_detections = sum(
        item.get("detection_source") == "generated_tests"
        for item in evaluated
    )

    missed_bugs = sum(
        item.get("detection_source") == "not_detected"
        for item in evaluated
    )

    integrity_verified = sum(
        item.get("integrity_status") == "verified"
        for item in evaluated
    )

    total = len(evaluated)

    return {
        "benchmarks_discovered": benchmarks_discovered,
        "benchmarks_evaluated": total,
        "bugs_detected": detected,
        "bugs_not_detected": total - detected,
        "detection_rate": (
            round(detected / total, 4) if total else None
        ),
        "original_test_detections": original_test_detections,
        "incremental_generated_test_detections": (
            generated_test_detections
        ),
        "missed_bugs": missed_bugs,
        "integrity_verified": integrity_verified,
        "integrity_rate": (
            round(integrity_verified / total, 4) if total else None
        ),
    }
