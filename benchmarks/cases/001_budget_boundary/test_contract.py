from buggy import is_within_budget as buggy_check
from fixed import is_within_budget as fixed_check


def test_expense_below_budget():
    assert buggy_check(80, 100) is True
    assert fixed_check(80, 100) is True

def test_expense_equal_budget():
    assert fixed_check(100, 100) is True

def test_expense_above_budget():
    assert buggy_check(120, 100) is False
    assert fixed_check(120, 100) is False
