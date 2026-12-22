def has_access(is_admin: bool, is_owner: bool) -> bool:
    """Bug: requires both admin and owner privileges."""
    return is_admin and is_owner
