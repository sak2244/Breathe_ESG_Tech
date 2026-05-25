"""Explicit validation/suspicion rules — no rules engine framework."""

from decimal import Decimal

from apps.emissions.models import ValidationState
from apps.ingestion.models import SourceType

KNOWN_UNITS = {
    "l", "liter", "liters", "litre", "litres",
    "gal", "gallon", "gallons",
    "kg", "kwh", "mwh", "km", "mi",
}
KNOWN_IATA = {
    "JFK", "LHR", "SFO", "LAX", "ORD", "DFW", "ATL", "DEN", "SEA", "BOS",
    "CDG", "FRA", "AMS", "MUC", "ZRH", "DXB", "SIN", "HKG", "NRT", "SYD",
    "XXX", "YYY", "ZZZ",
}


def evaluate_record(source_type: str, normalized: dict, context: dict | None = None) -> tuple[str, list[str]]:
    context = context or {}
    messages: list[str] = []
    severity = ValidationState.VALID

    def bump(level: str, msg: str):
        nonlocal severity
        messages.append(msg)
        order = [ValidationState.VALID, ValidationState.WARNING, ValidationState.SUSPICIOUS, ValidationState.FAILED]
        if order.index(level) > order.index(severity):
            severity = level

    unit = (normalized.get("unit") or "").strip().lower()
    currency_units = {"usd", "eur", "gbp", "cad", "chf", "jpy"}
    if source_type == SourceType.TRAVEL_EXPENSE:
        if unit and unit not in currency_units:
            bump(ValidationState.WARNING, f"Unrecognized currency: {normalized.get('unit')}")
    elif unit and unit not in KNOWN_UNITS:
        bump(ValidationState.FAILED, f"Unknown unit: {normalized.get('unit')}")

    if not normalized.get("activity_date") and not (
        normalized.get("period_start") and normalized.get("period_end")
    ):
        bump(ValidationState.FAILED, "Missing required activity or billing period dates.")

    qty = normalized.get("quantity")
    if qty is not None:
        try:
            q = Decimal(str(qty))
            if source_type == SourceType.SAP_PROCUREMENT and q < 0:
                bump(ValidationState.SUSPICIOUS, "Negative fuel/procurement quantity.")
        except Exception:
            bump(ValidationState.FAILED, "Invalid quantity value.")

    if source_type == SourceType.UTILITY_ELECTRICITY:
        meter = normalized.get("meter_id", "")
        if meter.lower() == "multiple":
            bump(ValidationState.WARNING, "Meter field is 'Multiple' — cannot attribute to single meter.")
        baseline = context.get("meter_baselines", {}).get(meter)
        if baseline and qty is not None:
            try:
                if Decimal(str(qty)) > Decimal(str(baseline)) * 3:
                    bump(ValidationState.SUSPICIOUS, "Electricity usage exceeds 3× historical baseline for meter.")
            except Exception:
                pass
        overlaps = context.get("meter_overlaps", {}).get(meter, False)
        if overlaps:
            bump(ValidationState.WARNING, "Overlapping billing periods for same meter.")

    if source_type == SourceType.TRAVEL_EXPENSE:
        origin = (normalized.get("metadata_json") or {}).get("from_airport", "")
        dest = (normalized.get("metadata_json") or {}).get("to_airport", "")
        if origin and dest and origin.upper() == dest.upper():
            bump(ValidationState.SUSPICIOUS, "Same origin and destination airport.")
        for code in (origin, dest):
            if code and code.upper() not in KNOWN_IATA:
                bump(ValidationState.WARNING, f"Unknown or unverified airport code: {code}")

    return severity, messages
