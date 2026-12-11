from target import is_within_budget


def test_expense_equal_to_budget():
    """An expense equal to the budget must be accepted.
    """
    assert is_within_budget(100, 100) is True