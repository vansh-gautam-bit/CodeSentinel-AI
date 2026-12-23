from target import calculate_tax


def test_half_cent_rounding():
    assert calculate_tax(1.14, 0.25) == 0.29


def test_normal_tax_calculation():
    assert calculate_tax(100, 0.10) == 10.00


def test_large_price_tax_calculation():
    assert calculate_tax(149.99, 0.10) == 15.00