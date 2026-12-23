def get_discount(price, discount_rate):
    if price is None:
        return 0

    return price * discount_rate