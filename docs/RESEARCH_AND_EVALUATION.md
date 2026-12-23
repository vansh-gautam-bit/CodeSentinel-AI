# CodeSentinel-AI
## Research and Evaluation

**Document status:** Updated research and implementation record
**Last updated:** 23 December 2026

---

## 1. Research Objective

Investigate whether combining developer-intent extraction, repository context, requirement-aware test generation, and execution-based feedback can improve automated bug-revealing test generation.

The broader research direction also explores whether multi-agent coordination can improve the effectiveness of an intent-aware testing pipeline compared with conventional code-based and single-agent approaches.

The current project is a working research prototype focused on requirement-aware analysis, candidate test generation, and execution-based bug detection.

---

## 2. Research Questions

The research is guided by the following questions:

**RQ1:** Does explicit developer intent improve generated test effectiveness compared with code-only generation?

**RQ2:** Does multi-agent coordination improve effectiveness compared with intent-aware single-agent generation?

**RQ3:** Does execution feedback improve generated test quality?

**RQ4:** What trade-offs exist between detection effectiveness, execution latency, and computational/API cost?

These questions define the broader research direction. They have not all been experimentally answered by the current prototype.

---

## 3. Current System Architecture

The implemented prototype follows a modular pipeline architecture.

Its current workflow consists of:

1. Repository ingestion and Python source discovery.
2. AST-based code analysis and function extraction.
3. Intent-related evidence extraction from function definitions and docstrings.
4. Requirement analysis and behavioral scenario extraction.
5. Existing test analysis and assertion extraction.
6. Evidence correlation between requirements, implementation, and existing tests.
7. Requirement-based coverage-gap identification.
8. Candidate test generation for identified supported gaps.
9. Candidate test execution.
10. Buggy-versus-fixed implementation evaluation.
11. Test-artifact integrity verification and experiment reporting.

The current `pipeline_orchestrator.py` coordinates these stages.

**Architecture clarification:** The current implementation uses modular pipeline orchestration. It does not yet implement a multi-agent system with independent agents, agent-to-agent communication, or delegated agent responsibilities.

Multi-agent orchestration remains a planned research direction.

---

## 4. Experimental Configurations

The broader research proposes three experimental configurations.

### A. Code-only baseline

Source code is provided to a test-generation model without explicit structured developer-intent information.

**Status:** Planned. A comparative implementation and evaluation have not yet been completed.

### B. Intent-aware baseline

Source code and structured developer intent are provided to a single test-generation system.

The current prototype implements requirement-aware analysis and candidate test generation using existing implementation and test evidence.

**Status:** Prototype functionality implemented. A controlled comparative baseline experiment has not yet been completed.

### C. Proposed multi-agent approach

Intent extraction, repository analysis, test generation, and execution-based validation are coordinated through a multi-agent workflow.

Potential agent responsibilities include:

- Requirement Analysis Agent
- Repository Analysis Agent
- Test Generation Agent
- Test Validation Agent
- Evaluation Agent

**Status:** Planned research. Multi-agent orchestration has not yet been implemented.

No comparative improvement between these three configurations is claimed at this stage.

---

## 5. Benchmark Strategy

### 5.1 Current synthetic benchmark suite

The current prototype has been evaluated using seven controlled synthetic benchmark cases.

| Benchmark | Scenario |
|---|---|
| 001 | Budget boundary validation |
| 002 | Budget overflow |
| 003 | Age eligibility |
| 004 | Access control |
| 005 | Null input handling |
| 006 | Decimal precision |
| 007 | Exception handling |

Each benchmark provides a requirement, an intentionally buggy implementation, a corrected implementation, and existing test evidence.

The benchmark suite is used to evaluate requirement analysis, test generation, defect detection, and test-artifact integrity.

### 5.2 Real-world benchmark strategy

BugsInPy was identified as an initial candidate for real-world evaluation.

The intended benchmark subset will be selected based on:

- Reproducible installation.
- Availability of buggy and fixed versions.
- Ability to execute relevant tests.
- Availability of defect information.
- Traceability between defect reports, commits, and implementation changes.

Real-world repository evaluation is planned as the next experimental expansion.

It has not yet been completed, and the current synthetic results must not be interpreted as real-world detection performance.

---

## 6. Test Correctness and Bug Detection

A generated test is considered bug-revealing when:

1. It executes against the buggy implementation.
2. It fails through an assertion failure associated with the expected defect.
3. The corresponding test passes against the fixed implementation.
4. The same test artifact is used for both evaluations.

Execution errors, import errors, collection errors, and timeouts are classified as inconclusive rather than successful defect detections.

### 6.1 Evaluation comparisons

The evaluator independently performs three comparisons:

**Existing tests:** Original test artifacts are executed against buggy and fixed implementations.

**Generated tests:** Generated candidate tests are independently executed against both implementations.

**Combined tests:** Original and generated tests are executed together against both implementations.

### 6.2 Detection attribution

The evaluator distinguishes the following detection sources:

- `original_tests`: Existing tests detect the defect.
- `generated_tests`: Generated-only tests detect the defect when existing tests did not.
- `combined_tests`: Combined tests establish detection when neither individual comparison establishes it.
- `not_detected`: No comparison establishes a defect signal.

Detection counts represent unique defects, not the number of successful comparison groups.

Generated-test attribution is incremental. This prevents a defect already detected by existing tests from being counted again as a new generated-test contribution.

### 6.3 Integrity verification

SHA-256 hashes are calculated to verify that test artifacts remain unchanged between buggy and fixed evaluations.

This helps ensure that differences in test content do not influence the comparison.

---

## 7. Current Experimental Results

### 7.1 Synthetic benchmark results

The latest recorded clean-clone evaluation produced the following results:

| Metric | Result |
|---|---:|
| Benchmarks discovered | 7 |
| Benchmarks evaluated | 7 |
| Conclusive evaluations | 7 |
| Inconclusive evaluations | 0 |
| Bugs detected | 7 |
| Missed bugs | 0 |
| Detection rate | 100% |
| Original-test detections | 6 |
| Incremental generated-test detections | 1 |
| Combined-test detections | 0 |
| Integrity verified | 7/7 |

The detection rate applies only to the seven controlled synthetic benchmark cases.

It does not establish general-purpose bug-detection accuracy.

### 7.2 Generated-test contribution

Benchmark 007, exception handling, provides the current example of incremental generated-test contribution.

The requirement specifies that:

`safe_divide(10, 0)` should raise `ValueError`.

Existing tests covered normal division scenarios but did not cover the zero-divisor case.

The system identified the missing scenario and generated a candidate test expecting `ValueError`.

Observed results:

| Comparison | Buggy implementation | Fixed implementation |
|---|---|---|
| Existing tests | 2 passed | 2 passed |
| Generated test | 1 assertion failure | 1 passed |
| Combined tests | 2 passed, 1 failed | 3 passed |

The buggy implementation raised `ZeroDivisionError`, while the fixed implementation raised the expected `ValueError`.

The generated test therefore exposed a defect that the existing tests did not detect.

The experiment report records:

- Detection source: `generated_tests`
- Unique defects detected: 1
- Comparisons evaluated: 3
- Inconclusive comparisons: 0
- Test-artifact integrity: Verified
- Oracle status: `pending_human_review`

### 7.3 Generation limitations observed

Benchmarks 004, 005, and 006 reported `no_tests_generated`.

Their defects were detected through existing tests.

These results demonstrate existing-test detection, not generated-test contribution.

### 7.4 Automated quality checks

The recorded clean-clone verification produced:

- Python version: 3.11.9
- Automated tests: 106 passed
- Ruff lint checks: All checks passed
- Synthetic benchmark evaluations: 7/7 conclusive

These checks establish reproducibility of the current prototype in the tested environment.

They do not establish generalization to arbitrary repositories.

---

## 8. Evaluation Metrics

The broader research intends to investigate the following metrics:

| Metric | Purpose | Current status |
|---|---|---|
| Bug-exposing test rate | Measures tests that expose known defects | Current paired defect detection implemented |
| Test execution success rate | Measures successful test execution | Execution outcomes recorded |
| Branch coverage | Measures executed code branches | Not yet evaluated |
| Mutation score | Measures sensitivity to injected mutations | Not yet evaluated |
| Bug detection precision | Measures correctness of defect detections | Independent labels still required |
| Execution latency | Measures execution time | Execution duration recorded |
| API/token cost | Measures model usage cost | Not yet evaluated |

The current prototype records detection outcomes, execution status, durations, and artifact integrity.

Metrics that require additional instrumentation or independently reviewed labels remain future evaluation work.

---

## 9. Reproducibility

Reproducibility is a core requirement of the project.

The current clean-clone verification was performed using:

- Repository: `vansh-gautam-bit/CodeSentinel-AI`
- Verified commit: `ea16ecfdf70a2f2749381092c7e1bbd7090a8c6a`
- Python: 3.11.9
- pytest: 9.2.0
- pytest-cov: 7.1.0
- Ruff: 0.17.7

The project was cloned into a separate directory, a fresh virtual environment was created, dependencies were installed from `requirements.txt`, and the automated tests and benchmark suite were executed.

### Reproduction commands

```bash
git clone https://github.com/vansh-gautam-bit/CodeSentinel-AI.git
cd CodeSentinel-AI

py -3.11 -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and execute checks:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python -m pytest -q
python -m ruff check .

python experiments/evaluation/run_benchmark_suite.py
```

### Experiment records

The following information should be recorded for future experiments:

- Benchmark version and case identifier.
- Repository commit hashes.
- Python and dependency versions.
- Model and model version, where applicable.
- Prompt version, where applicable.
- Experimental configuration.
- Random seed, where applicable.
- Execution logs and test results.
- Test-artifact integrity information.

The current synthetic benchmark reports are stored under:

`benchmarks/results/`

The suite-level summary is:

`benchmarks/results/benchmark_suite_summary.json`

---

## 10. Execution Safety

Untrusted repository code and generated tests must not be treated as safe to execute.

The current execution implementation uses temporary working directories and controlled benchmark fixtures.

**Important:** A temporary directory is not a secure sandbox.

The current prototype does not establish a hardened isolation boundary suitable for arbitrary untrusted repository execution.

Until stronger isolation is implemented, execution should remain restricted to approved fixtures.

### Planned security controls

- Non-root execution.
- Network disabled by default.
- CPU and memory limits.
- Execution timeouts.
- Restricted filesystem access.
- No host credentials.
- Disposable execution environments.
- Cleanup of temporary execution resources.

A restricted worker or container-based execution boundary should be implemented and tested before expanding execution to arbitrary external repositories.

---

## 11. Research Limitations

The current prototype has several limitations:

1. Evaluation relies on seven controlled synthetic benchmark cases.
2. Human review of expected requirement behavior remains pending.
3. Independently adjudicated false-positive and false-negative rates have not been established.
4. Candidate generation did not produce tests for three benchmark cases.
5. Comparative code-only and intent-aware baseline experiments have not been completed.
6. Multi-agent orchestration has not been implemented.
7. Real-world repository evaluation has not yet been completed.
8. Branch coverage and mutation score have not yet been evaluated.
9. Execution isolation requires further security hardening.
10. Generalization to larger repositories and other programming languages remains unevaluated.

These limitations must be considered when interpreting the current experimental results.

---

## 12. Future Research and Development

The next research stages are:

### Stage 1: Complete the current prototype

- Improve documentation and reproducibility.
- Review requirement oracles.
- Strengthen dependency management.
- Improve execution safety and reporting.

### Stage 2: Real-world repository evaluation

- Select reproducible Python repositories.
- Identify historical bugs with traceable fixes.
- Reconstruct buggy and fixed versions.
- Evaluate existing and generated tests.
- Record detection successes, misses, and inconclusive outcomes.
- Compare results across real-world defect cases.

### Stage 3: Multi-agent orchestration

Investigate whether specialized agents can improve the existing pipeline.

Potential responsibilities include requirement interpretation, repository analysis, candidate generation, validation, and evaluation.

### Stage 4: Comparative baseline experiments

Compare:

- Code-only test generation.
- Intent-aware single-agent test generation.
- Proposed multi-agent test generation.

Measure effectiveness, execution latency, and computational/API cost under controlled experimental conditions.

### Stage 5: Broader evaluation

Investigate:

- Additional repositories and programming languages.
- Branch coverage.
- Mutation testing.
- False-positive and false-negative rates.
- Robustness to incomplete or ambiguous requirements.

These stages represent planned research and development, not completed capabilities.

---

## 13. Research Integrity

All reported results must be supported by actual executions.

The project distinguishes between:

- Implemented functionality.
- Completed experiments.
- Preliminary observations.
- Planned research.
- Known limitations.

Synthetic benchmark results must not be presented as real-world validation.

Comparative improvements must not be claimed without completed controlled experiments.

Execution failures, missed defects, unsupported requirements, and inconclusive outcomes must be documented rather than omitted.

Human review of expected behavior remains necessary before treating benchmark oracles as independently validated.

The objective is to build a reproducible and evidence-driven research system for requirement-aware automated bug detection and test generation.
