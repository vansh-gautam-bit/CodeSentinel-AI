
from experiments.evaluation.run_benchmark_suite import (
    calculate_suite_metrics,
)


def make_result(
    detection_status="bug_detected",
    detection_source="original_tests",
    integrity_status="verified",
    evaluated_count=1,
):
    return {
        "bug_detection_status": detection_status,
        "detection_source": detection_source,
        "integrity_status": integrity_status,
        "evaluated_count": evaluated_count,
    }


def test_original_tests_detection_is_counted():
    results = [
        make_result(detection_source="original_tests"),
    ]

    metrics = calculate_suite_metrics(results, 1)

    assert metrics["bugs_detected"] == 1
    assert metrics["original_test_detections"] == 1
    assert metrics["incremental_generated_test_detections"] == 0
    assert metrics["missed_bugs"] == 0
    assert metrics["detection_rate"] == 1.0


def test_incremental_generated_detection_is_counted():
    results = [
        make_result(detection_source="generated_tests"),
    ]

    metrics = calculate_suite_metrics(results, 1)

    assert metrics["bugs_detected"] == 1
    assert metrics["original_test_detections"] == 0
    assert metrics["incremental_generated_test_detections"] == 1
    assert metrics["missed_bugs"] == 0


def test_undetected_bug_is_counted_as_missed():
    results = [
        make_result(
            detection_status="bug_not_detected",
            detection_source="not_detected",
        ),
    ]

    metrics = calculate_suite_metrics(results, 1)

    assert metrics["bugs_detected"] == 0
    assert metrics["bugs_not_detected"] == 1
    assert metrics["missed_bugs"] == 1
    assert metrics["detection_rate"] == 0.0


def test_evaluation_errors_are_excluded():
    results = [
        make_result(),
        {
            "bug_detection_status": "error",
            "detection_source": "not_available",
            "integrity_status": "not_verified",
        },
    ]

    metrics = calculate_suite_metrics(results, 2)

    assert metrics["benchmarks_discovered"] == 2
    assert metrics["benchmarks_evaluated"] == 1
    assert metrics["bugs_detected"] == 1
    assert metrics["integrity_verified"] == 1


def test_no_generated_candidates_can_still_detect_original_bug():
    # No candidate results are necessary for original-test attribution.
    results = [
        make_result(
            detection_source="original_tests",
            evaluated_count=1,
        ),
    ]

    metrics = calculate_suite_metrics(results, 1)

    assert metrics["original_test_detections"] == 1
    assert metrics["incremental_generated_test_detections"] == 0
    assert metrics["bugs_detected"] == 1


def test_empty_suite_returns_none_rates():
    metrics = calculate_suite_metrics([], 0)

    assert metrics["benchmarks_evaluated"] == 0
    assert metrics["bugs_detected"] == 0
    assert metrics["detection_rate"] is None
    assert metrics["integrity_rate"] is None
