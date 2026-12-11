
from pathlib import Path

from app.analysis.ast_analyzer import analyze_source
from app.analysis.evidence_correlator import correlate_evidence
from app.analysis.test_analyzer import analyze_test_source

PROJECT_ROOT = Path(__file__).resolve().parents[1]

BENCHMARK_DIR = (
    PROJECT_ROOT
    / "benchmarks"
    / "cases"
    / "001_budget_boundary"
)


def test_budget_benchmark_evidence_is_correlated():
    implementation_path = BENCHMARK_DIR / "buggy.py"
    test_path = BENCHMARK_DIR / "test_same_artifact.py"

    implementation_source = implementation_path.read_text(
        encoding="utf-8"
    )

    test_source = test_path.read_text(
        encoding="utf-8"
    )

    implementation_analysis = analyze_source(
        implementation_source,
        filename=str(implementation_path),
    )

    test_analysis = analyze_test_source(
        test_source,
        filename=str(test_path),
    )

    result = correlate_evidence(
        implementation_analysis,
        test_analysis,
    )

    assert result["matched_count"] == 1

    evidence = result["matched_evidence"][0]

    assert evidence["test_name"] == "test_expense_equal_to_budget"

    assert evidence["implementation_function"] == (
        "is_within_budget"
    )

    assert evidence["assertions"][0]["expression"] == (
        "is_within_budget(100, 100) is True"
    )
