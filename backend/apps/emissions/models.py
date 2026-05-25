from django.conf import settings
from django.db import models

from apps.ingestion.models import IngestionBatch, SourceType
from apps.organizations.models import Organization


class EmissionScope(models.TextChoices):
    SCOPE1 = "scope1", "Scope 1"
    SCOPE2 = "scope2", "Scope 2"
    SCOPE3 = "scope3", "Scope 3"


class ValidationState(models.TextChoices):
    VALID = "valid", "Valid"
    WARNING = "warning", "Warning"
    SUSPICIOUS = "suspicious", "Suspicious"
    FAILED = "failed", "Failed"


class ReviewStatus(models.TextChoices):
    PENDING_REVIEW = "pending_review", "Pending Review"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"


class RawRecord(models.Model):
    batch = models.ForeignKey(
        IngestionBatch, on_delete=models.CASCADE, related_name="raw_records"
    )
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="raw_records"
    )
    source_row_index = models.PositiveIntegerField()
    payload_json = models.JSONField()
    checksum = models.CharField(max_length=64)
    ingested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["source_row_index"]
        indexes = [models.Index(fields=["batch", "source_row_index"])]


class NormalizedRecord(models.Model):
    raw_record = models.OneToOneField(
        RawRecord, on_delete=models.CASCADE, related_name="normalized"
    )
    batch = models.ForeignKey(
        IngestionBatch, on_delete=models.CASCADE, related_name="normalized_records"
    )
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="normalized_records"
    )
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    scope = models.CharField(max_length=16, choices=EmissionScope.choices)
    category = models.CharField(max_length=128)
    quantity = models.DecimalField(max_digits=18, decimal_places=6, null=True, blank=True)
    unit = models.CharField(max_length=32, blank=True)
    activity_date = models.DateField(null=True, blank=True)
    period_start = models.DateField(null=True, blank=True)
    period_end = models.DateField(null=True, blank=True)
    facility_code = models.CharField(max_length=64, blank=True)
    vendor_code = models.CharField(max_length=64, blank=True)
    meter_id = models.CharField(max_length=128, blank=True)
    metadata_json = models.JSONField(default=dict, blank=True)
    validation_state = models.CharField(
        max_length=20,
        choices=ValidationState.choices,
        default=ValidationState.VALID,
    )
    validation_messages = models.JSONField(default=list, blank=True)
    review_status = models.CharField(
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING_REVIEW,
    )
    is_locked = models.BooleanField(default=False)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_records",
    )
    lineage = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "review_status"]),
            models.Index(fields=["organization", "validation_state"]),
            models.Index(fields=["batch"]),
        ]


class TransformationLog(models.Model):
    raw_record = models.ForeignKey(
        RawRecord, on_delete=models.CASCADE, related_name="transformations"
    )
    normalized_record = models.ForeignKey(
        NormalizedRecord,
        on_delete=models.CASCADE,
        related_name="transformations",
    )
    rules_applied = models.JSONField(default=list)
    transformed_payload = models.JSONField(default=dict)
    transformed_at = models.DateTimeField(auto_now_add=True)
