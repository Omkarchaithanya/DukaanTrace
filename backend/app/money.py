"""Deterministic integer-paise money utilities and Indian rupee formatting.

Invariant I1: All money arithmetic MUST use integer minor units (amount_paise: int).
"""

from __future__ import annotations

SUPPORTED_CURRENCY = "INR"
MAX_PAISE = 10_000_000_000_00  # ₹1,000 crore safety cap for overflow guard


def validate_paise(amount_paise: int, *, allow_zero: bool = True) -> int:
    """Validate that an amount is a strict integer in valid INR paise bounds."""
    if isinstance(amount_paise, bool) or not isinstance(amount_paise, int):
        raise TypeError("amount_paise must be an integer, never a float or bool")
    if amount_paise < 0 or (not allow_zero and amount_paise == 0):
        raise ValueError("amount_paise must be non-negative" if allow_zero else "amount_paise must be positive")
    if amount_paise > MAX_PAISE:
        raise ValueError("amount_paise exceeds maximum supported boundary")
    return amount_paise


def validate_currency(currency: str) -> str:
    """Only INR is supported in this prototype."""
    if not isinstance(currency, str) or currency.strip().upper() != SUPPORTED_CURRENCY:
        raise ValueError(f"Unsupported currency '{currency}'; only {SUPPORTED_CURRENCY} is allowed")
    return SUPPORTED_CURRENCY


def format_inr(amount_paise: int) -> str:
    """Format integer paise using Indian numbering system (e.g., 15000000 -> '₹1,50,000.00')."""
    validate_paise(amount_paise, allow_zero=True)
    rupees, paise = divmod(amount_paise, 100)
    s = str(rupees)
    if len(s) <= 3:
        grouped = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        grouped = ",".join(reversed(parts)) + "," + last3
    return f"₹{grouped}.{paise:02d}"


def format_inr_compact(amount_paise: int) -> str:
    """Format whole rupees without .00 when exact, otherwise with 2 decimals."""
    validate_paise(amount_paise, allow_zero=True)
    formatted = format_inr(amount_paise)
    return formatted[:-3] if formatted.endswith(".00") else formatted
