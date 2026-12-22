
def is_within_budget(amount: float, budget: float) -> bool:
    """
    Check whether an expense is within the given budget.

    BUG: Expenses exceeding the budget by exactly 1
    are incorrectly accepted.
    """
    return amount <= budget + 1
