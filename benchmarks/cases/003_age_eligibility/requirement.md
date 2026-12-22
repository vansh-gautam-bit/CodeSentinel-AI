# Requirement: Minimum Age Eligibility

## Requirement ID
REQ-003

## Benchmark Case
003 - Minimum Age Eligibility

## Purpose
Verify that eligibility requires meeting the specified minimum age.

## Expected Behaviour
A person must be at least the minimum age to qualify.

## Boundary Conditions

| Age | Minimum Age | Expected |
|---:|---:|---|
| 17 | 18 | False |
| 18 | 18 | True |
| 20 | 18 | True |

## Target Function
is_eligible(age, minimum_age)

## Linked Test
test_same_artifact.py

## Evidence Status
Illustrative benchmark requirement.

This requirement has not been independently adjudicated
against an external specification.

## Oracle Status
pending_human_review

## Validation Rule
The same test artifact must be executed against both buggy
and fixed implementations.