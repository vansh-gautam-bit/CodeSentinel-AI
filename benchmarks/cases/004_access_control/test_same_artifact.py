
from target import has_access


def test_admin_has_access():
    assert has_access(True, False) is True


def test_owner_has_access():
    assert has_access(False, True) is True


def test_regular_user_has_no_access():
    assert has_access(False, False) is False
