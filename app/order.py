"""Tính tổng tiền theo đơn vị đồng."""

FREE_SHIPPING_THRESHOLD = 300_000
SHIPPING_FEE = 20_000


def order_total(unit_price: int, quantity: int) -> int:
    """Tính tổng tiền, với đơn giá nguyên không âm và số lượng nguyên dương."""
    if unit_price < 0:
        raise ValueError("unit_price must not be negative")
    if quantity < 1:
        raise ValueError("quantity must be positive")

    subtotal = unit_price * quantity
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        return subtotal
    return subtotal + SHIPPING_FEE
