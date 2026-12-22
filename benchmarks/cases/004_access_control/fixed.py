
def has_access(is_admin: bool, is_owner: bool) -> bool:
    """Correct: admins OR owners should have access."""
    return is_admin or is_owner
