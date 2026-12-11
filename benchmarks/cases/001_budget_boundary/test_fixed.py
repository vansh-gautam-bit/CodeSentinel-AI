from fixed import is_within_budget


def test_boundary_condition():
    assert is_within_budget(100, 100) is True