import pytest

from app.order import order_total


@pytest.mark.parametrize(
    ("unit_price", "quantity", "expected"),
    [
        (100_000, 2, 220_000),
        (299_999, 1, 319_999),
        (100_000, 3, 300_000),
        (150_001, 2, 300_002),
    ],
)
def test_order_total(unit_price, quantity, expected):
    assert order_total(unit_price, quantity) == expected


@pytest.mark.parametrize(("unit_price", "quantity"), [(-1, 1), (100_000, 0)])
def test_invalid_order(unit_price, quantity):
    with pytest.raises(ValueError):
        order_total(unit_price, quantity)
