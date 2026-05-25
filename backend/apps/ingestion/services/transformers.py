import json
from decimal import Decimal
from pathlib import Path

from apps.emissions.models import EmissionScope
from apps.ingestion.models import SourceType
from services.normalization import normalize_unit, parse_date, parse_decimal

TRAVEL_CATEGORY_MAP = {
    "airfare": ("business_travel_air", EmissionScope.SCOPE3),
    "air": ("business_travel_air", EmissionScope.SCOPE3),
    "hotel": ("business_travel_lodging", EmissionScope.SCOPE3),
    "lodging": ("business_travel_lodging", EmissionScope.SCOPE3),
    "rail": ("business_travel_rail", EmissionScope.SCOPE3),
    "train": ("business_travel_rail", EmissionScope.SCOPE3),
    "taxi": ("business_travel_ground", EmissionScope.SCOPE3),
    "ground": ("business_travel_ground", EmissionScope.SCOPE3),
}

SAP_CATEGORY = "stationary_combustion_fuel"
UTILITY_CATEGORY = "purchased_electricity"

_airport_cache = None


def _load_airport_distances():
    global _airport_cache
    if _airport_cache is None:
        path = Path(__file__).resolve().parents[3] / "sample_data" / "airport_distances.json"
        if path.exists():
            _airport_cache = json.loads(path.read_text(encoding="utf-8"))
        else:
            _airport_cache = {}
    return _airport_cache


def transform_sap(canonical: dict) -> dict:
    qty = parse_decimal(canonical.get("quantity"))
    unit_raw = canonical.get("unit")
    unit, qty = normalize_unit(unit_raw, qty)
    return {
        "scope": EmissionScope.SCOPE1,
        "category": SAP_CATEGORY,
        "quantity": qty,
        "unit": unit or "",
        "activity_date": parse_date(canonical.get("activity_date")),
        "facility_code": str(canonical.get("facility_code") or ""),
        "vendor_code": str(canonical.get("vendor_code") or ""),
        "metadata_json": {
            "material_code": canonical.get("material_code"),
            "raw_unit": unit_raw,
        },
    }


def transform_utility(canonical: dict) -> dict:
    qty = parse_decimal(canonical.get("quantity"))
    unit_raw = canonical.get("unit")
    unit, qty = normalize_unit(unit_raw, qty)
    return {
        "scope": EmissionScope.SCOPE2,
        "category": UTILITY_CATEGORY,
        "quantity": qty,
        "unit": unit or "kWh",
        "activity_date": None,
        "period_start": parse_date(canonical.get("period_start")),
        "period_end": parse_date(canonical.get("period_end")),
        "meter_id": str(canonical.get("meter_id") or ""),
        "facility_code": str(canonical.get("service_id") or ""),
        "metadata_json": {
            "resource_type": canonical.get("resource_type"),
            "cost": canonical.get("cost"),
            "raw_unit": unit_raw,
        },
    }


def transform_travel(canonical: dict) -> dict:
    expense = (canonical.get("expense_type") or "").strip().lower()
    category, scope = TRAVEL_CATEGORY_MAP.get(
        expense, ("business_travel_other", EmissionScope.SCOPE3)
    )
    origin = (canonical.get("from_airport") or "").upper()
    dest = (canonical.get("to_airport") or "").upper()
    distances = _load_airport_distances()
    pair_key = f"{origin}-{dest}" if origin and dest else None
    distance_km = distances.get(pair_key)
    if distance_km is None and origin and dest:
        reverse = f"{dest}-{origin}"
        distance_km = distances.get(reverse)
    metadata = {
        "expense_type": canonical.get("expense_type"),
        "from_airport": origin,
        "to_airport": dest,
        "cabin_class": canonical.get("cabin_class"),
        "city": canonical.get("city"),
        "nights": canonical.get("nights"),
        "amount": canonical.get("amount"),
        "currency": canonical.get("currency"),
        "employee_id": canonical.get("employee_id"),
        "estimated_distance_km": distance_km,
        "distance_is_stub": True,
    }
    qty = parse_decimal(canonical.get("amount"))
    return {
        "scope": scope,
        "category": category,
        "quantity": qty,
        "unit": canonical.get("currency") or "USD",
        "activity_date": parse_date(canonical.get("activity_date")),
        "metadata_json": metadata,
    }


TRANSFORMERS = {
    SourceType.SAP_PROCUREMENT: transform_sap,
    SourceType.UTILITY_ELECTRICITY: transform_utility,
    SourceType.TRAVEL_EXPENSE: transform_travel,
}
