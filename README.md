# CodeSentinel AI

**An intent-aware framework for automated bug detection and test-case generation in software repositories.**

CodeSentinel AI is a Python-based research prototype that investigates how requirement-aware analysis, repository understanding, test coverage analysis, and automated test generation can support bug detection.

The framework analyzes Python repositories, identifies implementation and test evidence, detects requirement-related coverage gaps, generates candidate tests, and evaluates test artifacts against buggy and fixed implementations.

---

## 1. Project Overview

Traditional test-generation approaches often focus on code structure and existing execution paths. CodeSentinel AI explores an additional dimension: **understanding what the software is expected to do.**

The current prototype combines:

- Python repository scanning.
- AST-based implementation analysis.
- Function and dependency analysis.
- Intent extraction from function definitions and docstrings.
- Requirement analysis and scenario extraction.
- Existing test analysis and assertion extraction.
- Evidence correlation between requirements, implementation, and tests.
- Requirement-based coverage-gap identification.
- Automated candidate test generation.
- Candidate test execution.
- Buggy-versus-fixed implementation evaluation.
- SHA-256 test-artifact integrity verification.
- Structured experiment reporting.

## 2. System Workflow

The current pipeline follows these stages:

1. **Repository ingestion:** Scans the repository and identifies relevant Python files.
2. **Code analysis:** Extracts structural information, functions, dependencies, and intent-related evidence.
3. **Requirement analysis:** Processes written requirements into expected behavioral scenarios.
4. **Test analysis:** Examines existing tests and extracts assertion evidence.
5. **Evidence correlation:** Relates requirements, implementation behavior, and existing test coverage.
6. **Coverage-gap analysis:** Identifies requirement scenarios that are not covered by existing tests.
7. **Test generation:** Generates candidate tests for identified gaps.
8. **Execution:** Executes generated candidates against the implementation.
9. **Bug evaluation:** Evaluates identical test artifacts against buggy and fixed implementations.
10. **Reporting:** Records detection outcomes, execution evidence, and integrity results.

## 3. Current Evaluation Results

The current synthetic benchmark suite contains seven benchmark cases.

| Benchmark | Focus |
|---|---|
| 001 | Budget boundary validation |
| 002 | Budget overflow |
| 003 | Age eligibility |
| 004 | Access control |
| 005 | Null input handling |
| 006 | Decimal precision |
| 007 | Exception handling |

### Latest evaluation

| Metric | Result |
|---|---:|
| Benchmarks evaluated | 7 |
| Bugs detected | 7 |
| Synthetic detection rate | 100% |
| Original-test detections | 6 |
| Incremental generated-test detections | 1 |
| Missed bugs | 0 |
| Integrity verified | 7/7 |
| Automated test suite | 106 passed |
| Ruff checks | Passed |

**Important:** These results are from a small, controlled synthetic benchmark suite. They do not establish general-purpose or real-world bug detection accuracy.

### Demonstrated generated-test contribution

Benchmark 007, exception handling, demonstrates an important capability.

The existing tests covered normal division scenarios but did not cover division by zero.

The framework identified the missing exception scenario and generated a candidate test expecting `ValueError`.

The candidate passed against the fixed implementation and failed against the buggy implementation.

The original test artifact did not detect this defect, making this an example of incremental detection through generated candidate tests.

## 4. Evaluation Methodology

Each benchmark provides:

- A written requirement.
- An intentionally buggy implementation.
- A corrected implementation.
- An existing test artifact.

The evaluator performs three separate comparisons:

1. **Existing tests:** Executes the original test artifact against buggy and fixed implementations.
2. **Generated-only tests:** Executes generated candidate tests independently against both implementations.
3. **Combined tests:** Executes the original and generated tests together against both implementations.

A defect signal is recorded when:

1. The same test case fails with an assertion failure against the buggy implementation.
2. The corresponding test case passes against the fixed implementation.
3. The exact same test artifact is used in both evaluations.

Import errors, collection errors, execution errors, and timeouts are treated as inconclusive rather than successful defect detections.

### Test-artifact integrity

SHA-256 hashes are calculated to verify that the artifact remains unchanged between buggy and fixed evaluations.

This helps prevent differences in test content from affecting the comparison.

### Detection attribution

The evaluator distinguishes:

- `original_tests`: Existing tests detect the defect.
- `generated_tests`: Generated-only tests detect the defect when existing tests do not.
- `combined_tests`: The combined artifact detects the defect when neither individual comparison establishes detection.
- `not_detected`: No comparison establishes a defect signal.

Each benchmark represents one defect target. Detection counts therefore represent unique detected defects rather than the number of successful comparison groups.

Generated-test attribution is incremental. It does not establish general-purpose generated-test effectiveness.

Human review of expected behavior remains necessary.


## 5. Repository Structure

```text
CodeSentinel-AI/
│
├── app/
│   ├── analysis/
│   │   ├── assertion_analyzer.py
│   │   ├── ast_analyzer.py
│   │   ├── coverage_gap_analyzer.py
│   │   ├── dependency_analyzer.py
│   │   ├── evidence_correlator.py
│   │   ├── intent_analyzer.py
│   │   ├── requirement_analyzer.py
│   │   └── test_analyzer.py
│   │
│   ├── execution/
│   │   ├── bug_detection_evaluator.py
│   │   ├── candidate_test_runner.py
│   │   ├── pipeline_executor.py
│   │   └── report_writer.py
│   │
│   ├── generation/
│   │   ├── context_builder.py
│   │   ├── pipeline.py
│   │   └── test_generator.py
│   │
│   ├── ingestion/
│   │   └── repository_scanner.py
│   │
│   ├── orchestration/
│   │   ├── analysis_adapter.py
│   │   ├── pipeline_orchestrator.py
│   │   └── repository_analyzer.py
│   │
│   └── validation/
│       └── oracle_validator.py
│
├── benchmarks/
│   ├── cases/
│   │   ├── 001_budget_boundary/
│   │   ├── 002_budget_overflow/
│   │   ├── 003_age_eligibility/
│   │   ├── 004_access_control/
│   │   ├── 005_null_input_handling/
│   │   ├── 006_decimal_precision/
│   │   └── 007_exception_handling/
│   │
│   └── results/
│
├── experiments/
│   └── evaluation/
│       ├── run_same_test.py
│       └── run_benchmark_suite.py
│
├── tests/
├── requirements.txt
└── README.md
```

## 6. Installation

### Requirements

- Python >=3.11 and <3.14
- pip
- Git

The project has been developed and tested using Python 3.11.9.

### Clone the repository

```bash
git clone https://github.com/vansh-gautam-bit/CodeSentinel-AI.git
cd CodeSentinel-AI
```

### Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 7. Running the Project

### Run the automated test suite

```bash
python -m pytest -q
```

### Run lint checks

```bash
python -m ruff check .
```

### Run an individual experiment

```bash
python experiments/evaluation/run_same_test.py
```

### Run the complete synthetic benchmark suite

**Windows PowerShell / project root:**

```powershell
python experiments/evaluation/run_benchmark_suite.py
```

The benchmark suite executes every discovered benchmark and produces individual experiment reports alongside an aggregate summary.

## 8. Experiment Reports

Individual reports are saved in:

```text
benchmarks/results/
```

The suite-level summary is:

```text
benchmarks/results/benchmark_suite_summary.json
```

Individual reports use schema version `2.0` and contain:

| Field | Description |
|---|---|
| `experiment_id` | Unique experiment identifier |
| `timestamp_utc` | Experiment execution timestamp |
| `requirement` | Requirement evidence and metadata |
| `generation` | Generated test count, status, and details |
| `execution` | Candidate execution results |
| `bug_detection` | Buggy-versus-fixed evaluation and attribution |
| `integrity` | Test-artifact integrity status |
| `overall_status` | Overall pipeline status |

The suite summary includes aggregate detection metrics, original-test detections, incremental generated-test detections, missed bugs, and integrity verification.

## 9. Current Limitations

The current implementation is a research prototype. Its limitations include:

- Evaluation currently relies on a small synthetic benchmark suite.
- Human review of requirement correctness and expected behavior remains pending.
- Independently adjudicated false-positive and false-negative measurements are not yet available.
- Generated candidate evaluations include original tests, so standalone generated-test effectiveness has not yet been established.
- Comparisons against independent baseline test-generation approaches remain necessary.
- Execution isolation and security hardening require further development.
- Generalization to larger real-world repositories remains to be evaluated.

## 10. Research Objective and Future Work

The broader research objective is to investigate whether intent-aware analysis and coordinated analysis components can improve automated bug detection and test-case generation compared with approaches relying primarily on code structure.

Potential future directions include:

- Evaluation on real-world repositories and independently labelled defects.
- Comparison with conventional coverage-guided test generation.
- Improved requirement-to-test traceability.
- More comprehensive exception and boundary-condition generation.
- False-positive and false-negative analysis.
- Stronger execution isolation.
- Evaluation of multi-agent coordination.

These are research directions, not claims about completed prototype functionality.

## License

License information will be added when finalized.