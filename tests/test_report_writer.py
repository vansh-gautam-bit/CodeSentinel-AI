
import json

from app.execution.report_writer import save_experiment_report


def create_pipeline_result():
    return {
        "generation": {
            "generated_test_count": 2,
            "status": "completed",
        },
        "execution": {
            "total_runs": 1,
            "passed": 1,
            "failed": 0,
            "timed_out": 0,
            "total_duration_seconds": 0.5,
            "average_duration_seconds": 0.5,
            "results": [
                {
                    "test_id": "candidate_001",
                    "status": "passed",
                    "duration_seconds": 0.5,
                }
            ],
            "status": "passed",
        },
        "overall_status": "completed",
    }


def test_save_experiment_report(tmp_path):
    output_path = tmp_path / "reports" / "experiment_001.json"

    result = save_experiment_report(
        pipeline_result=create_pipeline_result(),
        output_path=output_path,
        experiment_id="experiment_001",
    )

    assert result["status"] == "saved"
    assert result["experiment_id"] == "experiment_001"
    assert result["schema_version"] == "2.0"
    assert output_path.is_file()

    report = json.loads(output_path.read_text(encoding="utf-8"))

    # Backward compatibility
    assert report["experiment_id"] == "experiment_001"
    assert report["timestamp_utc"]

    # V2 schema
    assert report["schema_version"] == "2.0"
    assert report["metadata"]["experiment_id"] == "experiment_001"
    assert report["generation"]["generated_test_count"] == 2
    assert report["execution"]["passed"] == 1
    assert report["execution"]["failed"] == 0
    assert report["overall_status"] == "completed"

    # Missing evidence must be explicitly identified.
    assert report["requirement"]["status"] == "not_provided"
    assert report["bug_detection"]["status"] == "not_evaluated"
    assert report["integrity"]["status"] == "not_provided"


def test_report_writer_creates_missing_directories(tmp_path):
    output_path = tmp_path / "new_folder" / "nested" / "report.json"

    save_experiment_report(
        pipeline_result=create_pipeline_result(),
        output_path=output_path,
        experiment_id="experiment_002",
    )

    assert output_path.is_file()


def test_report_writer_preserves_supplied_evidence(tmp_path):
    output_path = tmp_path / "experiment_003.json"

    requirement_evidence = {
        "requirement_id": "REQ-001",
        "sha256": "example_requirement_hash",
        "oracle_status": "pending_human_review",
    }

    bug_detection = {
        "bug_detected": True,
        "status": "evaluated",
    }

    integrity = {
        "test_unchanged": True,
        "status": "verified",
    }

    save_experiment_report(
        pipeline_result=create_pipeline_result(),
        output_path=output_path,
        experiment_id="experiment_003",
        requirement_evidence=requirement_evidence,
        bug_detection=bug_detection,
        integrity=integrity,
    )

    report = json.loads(output_path.read_text(encoding="utf-8"))

    assert report["requirement"] == requirement_evidence
    assert report["bug_detection"] == bug_detection
    assert report["integrity"] == integrity
