"""Tax rates by country for the demo shop (example rates, not tax advice)."""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")

# Example standard rates used by the demo. Real rates change: load them from
# your tax provider instead of hard-coding them.
RATES = {
    "MA": Decimal("0.20"),
    "FR": Decimal("0.20"),
    "DE": Decimal("0.19"),
    "ES": Decimal("0.21"),
    "US": Decimal("0.00"),  # sales tax depends on the state: not handled here
}


def rate_for(country: str) -> Decimal:
    """Return the tax rate for a two-letter country code."""
    try:
        return RATES[country.upper()]
    except KeyError:
        raise ValueError(f"No tax rate configured for {country!r}") from None


def tax_for(country: str, taxable: Decimal) -> Decimal:
    """Tax owed on an amount that is already discounted."""
    if taxable < 0:
        raise ValueError("taxable amount can't be negative")
    return (taxable * rate_for(country)).quantize(CENT, ROUND_HALF_UP)
