"""Strict ISO 3166 alpha-3 validation for national aggregate records."""

from __future__ import annotations

import re

import pycountry

# Kosovo is not assigned an official ISO 3166-1 alpha-3 code, but XKX is used
# by the World Bank and several international statistical systems.
EXTRA_ALPHA3_CODES = frozenset({"XKX"})


def is_valid_country_iso3(value: object) -> bool:
    """Return whether value is a recognized current or historic ISO alpha-3 code."""
    if not isinstance(value, str):
        return False
    code = value.strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", code):
        return False
    if code in EXTRA_ALPHA3_CODES:
        return True
    if pycountry.countries.get(alpha_3=code) is not None:
        return True
    return pycountry.historic_countries.get(alpha_3=code) is not None
