def is_eligible(age: int, minimum_age: int) -> bool:
    """
    Check whether a person meets the minimum age.

    BUG: Accepts people one year below the minimum age.
    """
    return age >= minimum_age - 1