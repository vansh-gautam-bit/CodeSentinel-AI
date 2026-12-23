from decimal import ROUND_HALF_UP, Decimal


def calculate_tax(price, tax_rate):
    amount = Decimal(str(price)) * Decimal(str(tax_rate))

    return float(
        amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    )