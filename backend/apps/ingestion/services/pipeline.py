from collections import defaultdict
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.audits.services import log_audit
from apps.emissions.models import NormalizedRecord, RawRecord, TransformationLog, ValidationState
from apps.ingestion.models import BatchStatus, IngestionBatch, SourceType
from apps.ingestion.services.mappers import apply_mapping, build_header_map
from apps.ingestion.services.parsers import parse_csv_bytes, row_checksum
from apps.ingestion.services.transformers import TRANSFORMERS
from services.json_utils import json_safe
from services.suspicion import evaluate_record


def _utility_context(rows: list[dict]) -> dict:
    meter_periods: dict[str, list] = defaultdict(list)
    meter_totals: dict[str, list] = defaultdict(list)
    for r in rows:
        meter = str(r.get("meter_id") or "")
        ps, pe = r.get("period_start"), r.get("period_end")
        if meter and ps and pe:
            meter_periods[meter].append((ps, pe))
        qty = r.get("quantity")
        if meter and qty is not None:
            try:
                meter_totals[meter].append(Decimal(str(qty)))
            except Exception:
                pass
    baselines = {
        m: (sum(vals) / len(vals) if vals else None)
        for m, vals in meter_totals.items()
    }
    overlaps = {}
    for meter, periods in meter_periods.items():
        overlaps[meter] = False
        sorted_p = sorted(periods)
        for i in range(1, len(sorted_p)):
            if sorted_p[i][0] <= sorted_p[i - 1][1]:
                overlaps[meter] = True
                break
    return {"meter_baselines": baselines, "meter_overlaps": overlaps}


@transaction.atomic
def run_ingestion_pipeline(batch: IngestionBatch, file_bytes: bytes, user) -> IngestionBatch:
    batch.status = BatchStatus.PROCESSING
    batch.save(update_fields=["status"])

    try:
        rows = parse_csv_bytes(file_bytes)
        header_map = build_header_map(batch.organization, batch.source_type)
        transformer = TRANSFORMERS[batch.source_type]

        canonical_rows = []
        for raw_row in rows:
            canonical_rows.append(apply_mapping(raw_row, header_map))

        context = {}
        if batch.source_type == SourceType.UTILITY_ELECTRICITY:
            pre_normalized = [transformer(c) for c in canonical_rows]
            context = _utility_context(pre_normalized)

        counts = {ValidationState.VALID: 0, ValidationState.WARNING: 0,
                  ValidationState.SUSPICIOUS: 0, ValidationState.FAILED: 0}

        for idx, (raw_row, canonical) in enumerate(zip(rows, canonical_rows)):
            checksum = row_checksum(raw_row)
            raw = RawRecord.objects.create(
                batch=batch,
                organization=batch.organization,
                source_row_index=idx + 1,
                payload_json=raw_row,
                checksum=checksum,
            )
            normalized_data = transformer(canonical)
            eval_ctx = context if batch.source_type == SourceType.UTILITY_ELECTRICITY else {}
            state, messages = evaluate_record(
                batch.source_type, normalized_data, eval_ctx
            )
            counts[state] = counts.get(state, 0) + 1

            record = NormalizedRecord.objects.create(
                raw_record=raw,
                batch=batch,
                organization=batch.organization,
                source_type=batch.source_type,
                scope=normalized_data["scope"],
                category=normalized_data["category"],
                quantity=normalized_data.get("quantity"),
                unit=normalized_data.get("unit") or "",
                activity_date=normalized_data.get("activity_date"),
                period_start=normalized_data.get("period_start"),
                period_end=normalized_data.get("period_end"),
                facility_code=normalized_data.get("facility_code", ""),
                vendor_code=normalized_data.get("vendor_code", ""),
                meter_id=normalized_data.get("meter_id", ""),
                metadata_json=normalized_data.get("metadata_json") or {},
                validation_state=state,
                validation_messages=messages,
                lineage={
                    "source_type": batch.source_type,
                    "batch_id": batch.id,
                    "file_name": batch.file_name,
                    "row_index": idx + 1,
                },
            )
            TransformationLog.objects.create(
                raw_record=raw,
                normalized_record=record,
                rules_applied=["column_map", "unit_normalize", "scope_assign"],
                transformed_payload=json_safe(normalized_data),
            )
            if messages:
                log_audit(
                    organization=batch.organization,
                    actor=user,
                    action="flag",
                    entity_type="normalized_record",
                    entity_id=record.id,
                    metadata={"messages": messages, "batch_id": batch.id},
                )

        batch.row_count = len(rows)
        batch.valid_count = counts.get(ValidationState.VALID, 0)
        batch.warning_count = counts.get(ValidationState.WARNING, 0)
        batch.suspicious_count = counts.get(ValidationState.SUSPICIOUS, 0)
        batch.failed_count = counts.get(ValidationState.FAILED, 0)
        batch.status = BatchStatus.COMPLETED
        batch.completed_at = timezone.now()
        batch.save()

        log_audit(
            organization=batch.organization,
            actor=user,
            action="upload",
            entity_type="ingestion_batch",
            entity_id=batch.id,
            metadata={"file_name": batch.file_name, "row_count": batch.row_count},
        )
        log_audit(
            organization=batch.organization,
            actor=user,
            action="normalize",
            entity_type="ingestion_batch",
            entity_id=batch.id,
            metadata={
                "valid": batch.valid_count,
                "warning": batch.warning_count,
                "suspicious": batch.suspicious_count,
                "failed": batch.failed_count,
            },
        )
    except Exception as exc:
        batch.status = BatchStatus.FAILED
        batch.error_summary = str(exc)
        batch.save(update_fields=["status", "error_summary"])
        raise

    return batch
