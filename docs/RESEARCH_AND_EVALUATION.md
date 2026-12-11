# CodeSentinel AI
## Research and Evaluation Plan

1. Research Objective
Investigate whether combining developer-intent extraction,
repository context, multi-agent coordination and
execution-based feedback improves automated bug-revealing
test generation.

2. Research Questions
RQ1: Does explicit developer intent improve generated
test effectiveness compared with code-only generation?

RQ2: Does multi-agent coordination improve effectiveness
compared with intent-aware single-agent generation?

RQ3: Does execution feedback improve generated test quality?

RQ4: What trade-offs exist between effectiveness, latency
and computational/API cost?
3. Experimental Configurations
A. Code-only baseline:
Source code is provided to an LLM for test generation.

B. Intent-aware baseline:
Source code and structured developer intent are provided
to a single LLM for test generation.

C. Proposed multi-agent approach:
Intent extraction, repository analysis, test generation
and execution-based validation are coordinated through
a multi-agent workflow.
4. Benchmark Strategy
Initial candidate: BugsInPy.

The benchmark subset will be selected based on:
- Reproducible installation
- Availability of buggy and fixed versions
- Ability to execute relevant tests
- Availability of defect information
5. Test Correctness
A generated test will be considered bug-exposing when:
- It executes against the buggy version.
- It fails for the expected defect-related reason.
- It passes against the corresponding fixed version.
Other outcomes will be classified separately.
6. Evaluation Metrics
- Bug-exposing test rate
- Test execution success rate
- Branch coverage
- Mutation score
- Bug detection precision
- Execution latency
- API/token cost
7. Reproducibility
Record:
- Benchmark version and case identifier
- Repository commit hashes
- Python and dependency versions
- Model and model version
- Prompt version
- Experimental configuration
- Random seed, where applicable
- Execution logs and test results
8. Execution Safety
Untrusted repository code and generated tests must
execute in an isolated environment.

Planned controls:
- Non-root execution
- Network disabled by default
- CPU and memory limits
- Execution timeout
- Restricted filesystem
- No host credentials
- Container cleanup
9. Research Integrity
All results will be based on actual executions.
Preliminary findings will be distinguished from final
results. Failed experiments and limitations will be
documented rather than omitted.