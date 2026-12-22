
# Requirement: Budget Overflow Validation

## Requirement ID
REQ-002

## Benchmark Case
002 - Budget Overflow Validation

## Purpose
Verify that expenses exceeding the available budget are rejected,
including expenses exceeding the budget by exactly one unit.

## Expected Behaviour
An expense greater than the budget must be rejected.

## Boundary Conditions

| Expense | Budget | Expected |
|---:|---:|---|
| 100 | 100 | True |
| 101 | 100 | False |
| 105 | 100 | False |

## Target Function
is_within_budget(amount, budget)

## Linked Test
test_same_artifact.py

## Evidence Status
Illustrative benchmark requirement.

This requirement was explicitly defined for the synthetic
CodeSentinel demonstration case. It has not been independently
adjudicated against an external specification or historical issue.

## Oracle Status
pending_human_review

## Validation Rule
The same test artifact must be executed against both buggy
and fixed implementations.

A failure on the buggy implementation and a pass on the
fixed implementation are necessary experimental observations,
but do not independently prove that the requirement is correct.
