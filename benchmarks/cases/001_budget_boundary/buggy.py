def is_within_budget(amount: float, budget: float) -> bool:
    """
    Check whether an expense is within the given budget.

    BUG: An expense exactly equal to the budget is incorrectly rejected.
    """

    return amount < budget