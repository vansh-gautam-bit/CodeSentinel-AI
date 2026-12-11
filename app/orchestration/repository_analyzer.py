from pathlib import Path

from app.analysis.ast_analyzer import analyze_file
from app.analysis.dependency_analyzer import analyze_dependencies
from app.analysis.intent_analyzer import analyze_intent
from app.analysis.test_analyzer import analyze_test_source
from app.ingestion.repository_scanner import scan_repository


def analyze_repository(repo_path: str) -> dict:
    """
    Scan a Python repository and analyze each discovered file.

    Returns a structured report containing file metadata
    and AST analysis results.
    """

    root = Path(repo_path).resolve()

    discovered_files = scan_repository(str(root))

    analyzed_files = []
    failed_files = []

    for file_info in discovered_files:
        file_path = root / file_info["path"]

        try:
            analysis = analyze_file(str(file_path))

            source = file_path.read_text(encoding="utf-8")

            if file_path.name.startswith("test_"):
                test_analysis = analyze_test_source(
                    source,
                    filename=file_info["path"],
                )
                analysis["test_analysis"] = test_analysis

            dependencies = analyze_dependencies(source)

            analysis["dependencies"] = dependencies["dependencies"]

            intent = analyze_intent(
                source,
                filename=file_info["path"],
            )

            analysis["intent"] = intent["functions"]

            analyzed_files.append({
                "path": file_info["path"],
                "size_bytes": file_info["size_bytes"],
                "analysis": analysis,
            })

        except SyntaxError as error:
            failed_files.append({
                "path": file_info["path"],
                "error_type": "SyntaxError",
                "message": error.msg,
                "line": error.lineno,
            })

        except UnicodeDecodeError as error:
            failed_files.append({
                "path": file_info["path"],
                "error_type": "UnicodeDecodeError",
                "message": str(error),
            })

    return {
        "repository": str(root),
        "total_files": len(discovered_files),
        "analyzed_files": len(analyzed_files),
        "failed_files": len(failed_files),
        "files": analyzed_files,
        "errors": failed_files,
    }