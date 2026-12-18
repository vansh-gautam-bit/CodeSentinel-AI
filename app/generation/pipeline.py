
from pathlib import Path

from app.analysis.requirement_analyzer import (
    analyze_requirement_file,
)
from app.generation.context_builder import build_function_context
from app.generation.test_generator import generate_candidate_tests


def run_generation_pipeline(
    requirement_path: str | Path,
    implementation_analysis: dict,
    test_analysis: dict,
) -> dict:
    """
    Run requirement extraction, coverage analysis,
    and candidate test generation.

    Generated tests are proposals. They are not executed here.
    """

    # Stage 1: Extract requirement-backed scenarios.
    requirement = analyze_requirement_file(requirement_path)

    # Stage 2: Build function context and identify coverage gaps.
    context = build_function_context(
        implementation_analysis=implementation_analysis,
        test_analysis=test_analysis,
        candidate_cases=requirement["candidate_cases"],
    )

    generated_tests = []

    # Stage 3: Generate tests for each function's uncovered scenarios.
    for function_context in context["functions"]:
        coverage = function_context.get("coverage_analysis")

        if coverage is None:
            continue

        candidate_gaps = coverage["candidate_gaps"]

        if not candidate_gaps:
            continue

        generated = generate_candidate_tests(
            function_name=function_context["function"],
            candidate_gaps=candidate_gaps,
        )

        generated_tests.append(generated)

    return {
        "requirement": {
            "requirement_id": requirement["requirement_id"],
            "target_function": requirement["target_function"],
            "oracle_status": requirement["oracle_status"],
            "scenario_count": requirement["scenario_count"],
        },
        "analysis": context,
        "generated_tests": generated_tests,
        "generated_test_count": sum(
            item["generated_count"]
            for item in generated_tests
        ),
        "status": (
            "tests_generated"
            if generated_tests
            else "no_candidate_gaps"
        ),
    }
