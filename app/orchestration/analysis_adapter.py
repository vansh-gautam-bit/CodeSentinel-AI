
import re
from pathlib import Path


def _extract_function_name(target_function: str) -> str:
    """Extract a function name from a name or full signature."""
    match = re.match(
        r"^\s*([a-zA-Z_]\w*)\s*(?:\(.*\))?\s*$",
        target_function,
    )

    if not match:
        raise ValueError(
            f"Invalid target function format: {target_function}"
        )

    return match.group(1)


def build_generation_inputs(
    repository_analysis: dict,
    target_function: str,
    preferred_source_file: str | Path | None = None,
) -> dict:
    """Build generation inputs using an explicitly selected implementation."""
    function_name = _extract_function_name(target_function)

    implementation_functions = []
    test_functions = []

    for file_info in repository_analysis.get("files", []):
        file_path = file_info["path"]
        analysis = file_info.get("analysis", {})

        is_test_file = Path(file_path).name.startswith("test_")

        if is_test_file:
            test_analysis = analysis.get("test_analysis", {})
            test_functions.extend(test_analysis.get("tests", []))
            continue

        for function in analysis.get("functions", []):
            if function.get("name") != function_name:
                continue

            intent = next(
                (
                    item for item in analysis.get("intent", [])
                    if item.get("name") == function_name
                ),
                {},
            )

            implementation_functions.append({
                "name": function["name"],
                "arguments": function.get("arguments", []),
                "docstring": intent.get("docstring"),
                "source_file": file_path,
            })

    if preferred_source_file is not None:
        preferred = Path(preferred_source_file).as_posix()

        implementation_functions = [
            item for item in implementation_functions
            if Path(item["source_file"]).as_posix() == preferred
        ]

    if not implementation_functions:
        raise ValueError(
            f"Implementation function not found: {function_name}"
        )

    if len(implementation_functions) > 1:
        raise ValueError(
            f"Multiple implementations found for {function_name}. "
            "Provide a specific preferred_source_file."
        )

    selected = implementation_functions[0]

    return {
        "implementation_analysis": {
            "functions": [{
                "name": selected["name"],
                "arguments": selected["arguments"],
                "docstring": selected["docstring"],
                "source_file": selected["source_file"],
            }],
        },
        "test_analysis": {
            "tests": test_functions,
        },
        "implementation_file": selected["source_file"],
    }
