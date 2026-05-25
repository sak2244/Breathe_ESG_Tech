from django.utils import timezone

from apps.audits.services import log_audit
from apps.emissions.models import NormalizedRecord, ReviewStatus


class RecordLockedError(Exception):
    pass


def approve_record(record: NormalizedRecord, user, notes: str = "") -> NormalizedRecord:
    if record.is_locked:
        raise RecordLockedError("Record is already approved and locked.")
    before = _snapshot(record)
    record.review_status = ReviewStatus.APPROVED
    record.is_locked = True
    record.approved_at = timezone.now()
    record.approved_by = user
    record.save(
        update_fields=[
            "review_status",
            "is_locked",
            "approved_at",
            "approved_by",
            "updated_at",
        ]
    )
    log_audit(
        organization=record.organization,
        actor=user,
        action="approve",
        entity_type="normalized_record",
        entity_id=record.id,
        before_json=before,
        after_json=_snapshot(record),
        metadata={"notes": notes, "batch_id": record.batch_id},
    )
    return record


def reject_record(
    record: NormalizedRecord, user, reason: str = ""
) -> NormalizedRecord:
    if record.is_locked:
        raise RecordLockedError("Cannot reject a locked approved record.")
    before = _snapshot(record)
    record.review_status = ReviewStatus.REJECTED
    record.save(update_fields=["review_status", "updated_at"])
    log_audit(
        organization=record.organization,
        actor=user,
        action="reject",
        entity_type="normalized_record",
        entity_id=record.id,
        before_json=before,
        after_json=_snapshot(record),
        metadata={"reason": reason, "batch_id": record.batch_id},
    )
    return record


def _snapshot(record: NormalizedRecord) -> dict:
    return {
        "id": record.id,
        "review_status": record.review_status,
        "is_locked": record.is_locked,
        "validation_state": record.validation_state,
        "quantity": str(record.quantity) if record.quantity is not None else None,
        "unit": record.unit,
        "category": record.category,
    }
