from target import is_eligible


def test_below_minimum_age():
    assert is_eligible(17, 18) is False


def test_equal_to_minimum_age():
    assert is_eligible(18, 18) is True