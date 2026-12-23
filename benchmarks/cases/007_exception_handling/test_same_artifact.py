from target import safe_divide


def test_normal_division():
    assert safe_divide(10, 2) == 5


def test_another_normal_division():
    assert safe_divide(20, 4) == 5