
import json
from datetime import datetime, timezone
from pathlib import Path


def save_experiment_report(
    pipeline_result: dict,
    output_path: str | Path,
    experiment_id: str,
    requirement_evidence: dict | None = None,
    bug_detection: dict | None = None,
    integrity: dict | None = None,
) -> dict:
    """Save pipeline results as a structured experiment report."""

    generation = pipeline_result["generation"]
    execution = pipeline_result["execution"]

    timestamp = datetime.now(timezone.utc).isoformat()

    report = {
        "schema_version": "2.0",
        "experiment_id": experiment_id,
        "timestamp_utc": timestamp,
        "metadata": {
            "experiment_id": experiment_id,
            "timestamp_utc": timestamp,
        },
        "requirement": requirement_evidence or {
            "status": "not_provided",
        },
        "generation": {
            "generated_test_count": generation[
                "generated_test_count"
            ],
            "status": generation["status"],
            "details": generation,
        },
        "execution": execution,
        "bug_detection": bug_detection or {
            "status": "not_evaluated",
        },
        "integrity": integrity or {
            "status": "not_provided",
        },
        "overall_status": pipeline_result["overall_status"],
    }

    report_path = Path(output_path)
    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    return {
        "report_path": str(report_path),
        "experiment_id": experiment_id,
        "schema_version": "2.0",
        "status": "saved",
    }
