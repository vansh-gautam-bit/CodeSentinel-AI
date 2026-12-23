import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Ensure the project root is available for app package imports.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.orchestration.pipeline_orchestrator import run_repository_pipeline  # noqa: E402


def calculate_suite_metrics(
    results: list[dict],
    benchmarks_discovered: int,
) -> dict:
    """Calculate aggregate benchmark detection and integrity metrics."""

    evaluated = [
        item for item in results
        if item.get("evaluated_count", 0) > 0
    ]

    detected_items = [
        item for item in evaluated
        if item.get("bug_detection_status") == "bug_detected"
    ]

    inconclusive_items = [
        item for item in evaluated
        if item.get("bug_detection_status") == "inconclusive"
    ]

    missed_items = [
        item for item in evaluated
        if item.get("bug_detection_status") in {
            "not_detected",
            "bug_not_detected",
        }
    ]

    original_detections = sum(
        item.get("detection_source") == "original_tests"
        for item in detected_items
    )

    generated_detections = sum(
        item.get("detection_source") == "generated_tests"
        for item in detected_items
    )

    combined_detections = sum(
        item.get("detection_source") == "combined_tests"
        for item in detected_items
    )

    integrity_verified = sum(
        item.get("integrity_status") == "verified"
        for item in evaluated
    )

    total = len(evaluated)
    detected = len(detected_items)
    missed = len(missed_items)
    inconclusive = len(inconclusive_items)
    conclusive = total - inconclusive

    return {
        "benchmarks_discovered": benchmarks_discovered,
        "benchmarks_evaluated": total,
        "benchmarks_conclusive": conclusive,
        "benchmarks_inconclusive": inconclusive,
        "bugs_detected": detected,
        "bugs_not_detected": missed,
        "detection_rate": (
            round(detected / conclusive, 4) if conclusive else None
        ),
        "original_test_detections": original_detections,
        "incremental_generated_test_detections": generated_detections,
        "combined_test_detections": combined_detections,
        "missed_bugs": missed,
        "integrity_verified": integrity_verified,
        "integrity_rate": (
            round(integrity_verified / total, 4) if total else None
        ),
    }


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

    metrics = calculate_suite_metrics(
        results=results,
        benchmarks_discovered=len(benchmark_dirs),
    )

    summary = {
        "suite_id": "codesentinel_multi_benchmark_evaluation",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "metrics": metrics,
        "results": results,
        "limitations": [
            "Synthetic benchmark results only.",
            "Human oracle review remains pending.",
            "Generated-test attribution is incremental: generated "
            "tests receive credit only when original tests did not "
            "detect the defect.",
            "Original, generated, and combined test comparisons are "
            "reported separately.",
            "Inconclusive evaluations are excluded from the conclusive "
            "detection-rate denominator.",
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
    print(f"Benchmarks evaluated: {metrics['benchmarks_evaluated']}")
    print(f"Conclusive evaluations: {metrics['benchmarks_conclusive']}")
    print(f"Inconclusive evaluations: {metrics['benchmarks_inconclusive']}")
    print(f"Bugs detected: {metrics['bugs_detected']}")
    print(f"Detection rate: {metrics['detection_rate']}")
    print(f"Original-test detections: {metrics['original_test_detections']}")
    print(
        "Incremental generated-test detections: "
        f"{metrics['incremental_generated_test_detections']}"
    )
    print(f"Combined-test detections: {metrics['combined_test_detections']}")
    print(f"Missed bugs: {metrics['missed_bugs']}")
    print(f"Integrity verified: {metrics['integrity_verified']}")
    print(f"Summary saved: {summary_path}")

    return summary


if __name__ == "__main__":
    run_benchmark_suite()
