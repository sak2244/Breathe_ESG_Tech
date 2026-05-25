"""Unit and date normalization helpers."""

from datetime import datetime
from decimal import Decimal, InvalidOperation

UNIT_TO_CANONICAL = {
    "l": "L",
    "liter": "L",
    "liters": "L",
    "litre": "L",
    "litres": "L",
    "gal": "L",
    "gallon": "L",
    "gallons": "L",
    "kg": "kg",
    "kwh": "kWh",
    "mwh": "kWh",
    "km": "km",
    "mi": "km",
}

GAL_TO_L = Decimal("3.78541")
MWH_TO_KWH = Decimal("1000")
MI_TO_KM = Decimal("1.60934")


def parse_date(value: str | None):
    if not value or not str(value).strip():
        return None
    s = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y", "%d/%m/%Y", "%Y%m%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def normalize_unit(unit: str | None, quantity: Decimal | None) -> tuple[str | None, Decimal | None]:
    if not unit:
        return None, quantity
    key = unit.strip().lower()
    canonical = UNIT_TO_CANONICAL.get(key, unit)
    if quantity is None:
        return canonical, quantity
    try:
        q = Decimal(str(quantity))
    except (InvalidOperation, TypeError):
        return canonical, quantity
    if key in ("gal", "gallon", "gallons"):
        return "L", q * GAL_TO_L
    if key == "mwh":
        return "kWh", q * MWH_TO_KWH
    if key in ("mi",):
        return "km", q * MI_TO_KM
    return canonical, q


def parse_decimal(value) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, TypeError):
        return None
