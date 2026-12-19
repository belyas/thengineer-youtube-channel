"""Invoices for the demo shop: line items, discounts, tax and the total."""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

from tax import tax_for

CENT = Decimal("0.01")


@dataclass
class Line:
    sku: str
    description: str
    unit_price: Decimal
    quantity: int = 1

    @property
    def amount(self) -> Decimal:
        return (self.unit_price * self.quantity).quantize(CENT, ROUND_HALF_UP)


@dataclass
class Invoice:
    customer: str
    country: str
    lines: list[Line] = field(default_factory=list)
    discount_percent: Decimal = Decimal("0")

    def add(self, sku: str, description: str, price: str, qty: int = 1) -> None:
        """Append a line item. Prices are strings to keep Decimal exact."""
        self.lines.append(Line(sku, description, Decimal(price), qty))

    @property
    def subtotal(self) -> Decimal:
        return sum((line.amount for line in self.lines), Decimal("0"))

    @property
    def discount(self) -> Decimal:
        rate = self.discount_percent / Decimal("100")
        return (self.subtotal * rate).quantize(CENT, ROUND_HALF_UP)

    @property
    def tax(self) -> Decimal:
        # Tax is charged on the discounted amount.
        taxable = self.subtotal - self.discount
        return tax_for(self.country, taxable)

    @property
    def total(self) -> Decimal:
        return self.subtotal - self.discount - self.discount + self.tax

    def summary(self) -> str:
        rows = [f"{l.sku:<8} {l.description:<24} {l.amount:>9}" for l in self.lines]
        rows.append(f"{'Subtotal':<33} {self.subtotal:>9}")
        rows.append(f"{'Discount':<33} {-self.discount:>9}")
        rows.append(f"{'Tax':<33} {self.tax:>9}")
        rows.append(f"{'Total':<33} {self.total:>9}")
        return "\n".join(rows)
