
# CodeSentinel AI

An intent-aware framework for automated bug detection and test-case generation in software repositories.

## Overview

CodeSentinel AI is a Python-based research prototype designed to analyze software repositories, extract structural and intent-related information, correlate implementation code with existing tests, and evaluate buggy and fixed implementations.

The current prototype includes:

- Python repository scanning.
- AST-based code analysis.
- Function and dependency analysis.
- Intent extraction from function definitions and docstrings.
- Test analysis and evidence correlation.
- Oracle evidence validation.
- Reproducible buggy-versus-fixed benchmark execution.

## Current Project Status

The project is under active development.

The current evaluation includes a synthetic benchmark:

**Experiment 001: Budget Boundary Validation**

It checks whether an expense equal to the available budget is accepted.

The same test artifact is executed against buggy and fixed implementations. Its SHA-256 hash is recorded to verify that the test remains unchanged.

This is a synthetic demonstration, not a real-world bug evaluation.

## Requirements

- Python >=3.11 and <3.14
- pip
- Git

The project has been developed and tested with Python 3.11.9.

## Installation

Clone the repository:

```bash
git clone https://github.com/vansh-gautam-bit/CodeSentinel-AI.git
cd CodeSentinel-AI
```

Create a virtual environment:

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running Tests

Run the complete test suite:

```bash
python -m pytest -q
```

Run lint checks:

```bash
python -m ruff check .
```

## Running the Synthetic Benchmark

Execute:

```bash
python experiments/evaluation/run_same_test.py
```

The experiment compares the same test artifact against:

1. The buggy implementation.
2. The fixed implementation.

The generated report is saved to:

```text
benchmarks/results/experiment_001.json
```

## Understanding the Experiment Report

The JSON report records:

| Field | Meaning |
|---|---|
| experiment_id | Unique experiment identifier |
| test_sha256 | SHA-256 hash of the test artifact |
| test_unchanged | Whether the same test artifact was used |
| experiment_integrity | Integrity verification status |
| requirement | Linked requirement ID, file, hash and content |
| buggy | Result from the buggy implementation |
| fixed | Result from the fixed implementation |
| oracle_status | Human-review status of expected behavior |

Possible experiment classifications include:

- `passed`
- `assertion_failure`
- `collection_or_import_error`
- `execution_error`

An experiment passing does not automatically establish that its requirement or oracle is correct.

## Benchmark Case

Location:

```text
benchmarks/cases/001_budget_boundary/
```

Important files:

- `requirement.md` — written requirement REQ-001.
- `buggy.py` — intentionally incorrect implementation.
- `fixed.py` — corrected demonstration implementation.
- `test_same_artifact.py` — shared test artifact.

## Current Limitations

- The current benchmark is synthetic.
- Real-world bug evaluation is still pending.
- Oracle decisions require human review.
- Fair baseline comparisons are not yet complete.
- Execution isolation and security hardening remain future work.
- AI-based test generation and multi-agent evaluation are under development.

## Research Objective

The broader objective is to investigate whether intent-aware analysis and multi-agent coordination can improve automated bug detection and test-case generation compared with code-only approaches.

## License

License information will be added when finalized.
