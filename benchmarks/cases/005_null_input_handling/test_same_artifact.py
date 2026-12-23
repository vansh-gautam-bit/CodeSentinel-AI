from target import get_discount


def test_none_price_returns_zero():
    assert get_discount(None, 0.10) == 0


def test_ten_percent_discount():
    assert get_discount(100, 0.10) == 10


def test_twenty_percent_discount():
    assert get_discount(200, 0.20) == 40