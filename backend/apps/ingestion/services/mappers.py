"""Default column mappings and header normalization."""

from apps.ingestion.models import ColumnMapping, SourceType

DEFAULT_MAPPINGS = {
    SourceType.SAP_PROCUREMENT: {
        "WERKS": "facility_code",
        "Werk": "facility_code",
        "LIFNR": "vendor_code",
        "Lieferant": "vendor_code",
        "MATNR": "material_code",
        "MENGE": "quantity",
        "Menge": "quantity",
        "MEINS": "unit",
        "Einheit": "unit",
        "BUDAT": "activity_date",
        "Budat": "activity_date",
    },
    SourceType.UTILITY_ELECTRICITY: {
        "Service": "service_id",
        "Meter": "meter_id",
        "TYPE": "resource_type",
        "START DATE": "period_start",
        "END DATE": "period_end",
        "USAGE": "quantity",
        "UNITS": "unit",
        "COST": "cost",
    },
    SourceType.TRAVEL_EXPENSE: {
        "Expense Type": "expense_type",
        "Transaction Date": "activity_date",
        "Amount": "amount",
        "Currency": "currency",
        "From Location": "from_airport",
        "To Location": "to_airport",
        "Class": "cabin_class",
        "City": "city",
        "Nights": "nights",
        "Employee ID": "employee_id",
    },
}


def build_header_map(organization, source_type: str) -> dict[str, str]:
    mapping = dict(DEFAULT_MAPPINGS.get(source_type, {}))
    db_maps = ColumnMapping.objects.filter(
        organization=organization,
        source_type=source_type,
        is_active=True,
    )
    for cm in db_maps:
        mapping[cm.source_header] = cm.canonical_field
    return mapping


def apply_mapping(row: dict, header_map: dict[str, str]) -> dict:
    canonical = {}
    for src_key, value in row.items():
        key = src_key.strip()
        field = header_map.get(key) or header_map.get(key.upper()) or header_map.get(key.title())
        if field:
            canonical[field] = value
        else:
            canonical[f"_raw_{key}"] = value
    return canonical
