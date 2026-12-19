"""Tests for invoice.py. Run: python test_invoice.py"""
from decimal import Decimal

from invoice import Invoice


def test_subtotal() -> None:
    inv = Invoice("Acme", "FR")
    inv.add("BK-1", "Book", "20.00", 2)
    inv.add("PN-2", "Pen", "1.50", 4)
    assert inv.subtotal == Decimal("46.00"), inv.subtotal


def test_tax_without_discount() -> None:
    inv = Invoice("Acme", "DE")
    inv.add("BK-1", "Book", "100.00")
    assert inv.tax == Decimal("19.00"), inv.tax
    assert inv.total == Decimal("119.00"), inv.total


def test_total_with_discount() -> None:
    inv = Invoice("Acme", "MA", discount_percent=Decimal("10"))
    inv.add("BK-1", "Book", "100.00")
    assert inv.total == Decimal("108.00"), f"total is {inv.total}, expected 108.00"


if __name__ == "__main__":
    for test in (test_subtotal, test_tax_without_discount, test_total_with_discount):
        try:
            test()
            print(f"PASS {test.__name__}")
        except AssertionError as err:
            print(f"FAIL {test.__name__}: {err}")
