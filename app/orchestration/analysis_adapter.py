
import re


def _extract_function_name(target_function: str) -> str:
    """Extract the function name from a name or full signature."""
    match = re.match(r"^\s*([a-zA-Z_]\w*)\s*(?:\(.*\))?\s*$", target_function)

    if not match:
        raise ValueError(
            f"Invalid target function format: {target_function}"
        )

    return match.group(1)



def build_generation_inputs(
    repository_analysis: dict,
    target_function: str,
) -> dict:
    """Build generation inputs, preferring the fixed benchmark implementation."""
    function_name = _extract_function_name(target_function)

    implementation_functions = []
    test_functions = []

    for file_info in repository_analysis.get("files", []):
        file_path = file_info["path"]
        analysis = file_info.get("analysis", {})

        is_test_file = file_path.split("/")[-1].startswith("test_")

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

    if not implementation_functions:
        raise ValueError(
            f"Implementation function not found: {function_name}"
        )

    if len(implementation_functions) > 1:
        fixed_matches = [
            item for item in implementation_functions
            if item["source_file"].endswith("/fixed.py")
        ]

        if len(fixed_matches) == 1:
            implementation_functions = fixed_matches
        else:
            raise ValueError(
                f"Multiple implementations found for {function_name}. "
                "Please provide a more specific target."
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
