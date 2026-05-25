from django.conf import settings
from django.db import models

from apps.organizations.models import Organization


class AuditAction(models.TextChoices):
    UPLOAD = "upload", "Upload"
    NORMALIZE = "normalize", "Normalize"
    FLAG = "flag", "Flag"
    EDIT = "edit", "Edit"
    APPROVE = "approve", "Approve"
    REJECT = "reject", "Reject"


class AuditEvent(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="audit_events"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="audit_events",
    )
    action = models.CharField(max_length=32, choices=AuditAction.choices)
    entity_type = models.CharField(max_length=64)
    entity_id = models.PositiveIntegerField()
    before_json = models.JSONField(null=True, blank=True)
    after_json = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "entity_type", "entity_id"]),
            models.Index(fields=["organization", "created_at"]),
        ]
