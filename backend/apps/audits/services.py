from apps.audits.models import AuditAction, AuditEvent


def log_audit(
    *,
    organization,
    actor,
    action: str,
    entity_type: str,
    entity_id: int,
    before_json=None,
    after_json=None,
    metadata=None,
) -> AuditEvent:
    if action not in AuditAction.values:
        action = action
    return AuditEvent.objects.create(
        organization=organization,
        actor=actor,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        before_json=before_json,
        after_json=after_json,
        metadata=metadata or {},
    )
