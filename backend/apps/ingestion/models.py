from django.conf import settings
from django.db import models

from apps.organizations.models import Organization


class SourceType(models.TextChoices):
    SAP_PROCUREMENT = "sap_procurement", "SAP Fuel & Procurement"
    UTILITY_ELECTRICITY = "utility_electricity", "Utility Electricity"
    TRAVEL_EXPENSE = "travel_expense", "Corporate Travel"


class BatchStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class IngestionBatch(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="batches"
    )
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    status = models.CharField(
        max_length=20, choices=BatchStatus.choices, default=BatchStatus.PENDING
    )
    file_name = models.CharField(max_length=512)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_batches",
    )
    row_count = models.PositiveIntegerField(default=0)
    valid_count = models.PositiveIntegerField(default=0)
    warning_count = models.PositiveIntegerField(default=0)
    suspicious_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    error_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.file_name} ({self.source_type})"


class ColumnMapping(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="column_mappings"
    )
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    source_header = models.CharField(max_length=128)
    canonical_field = models.CharField(max_length=128)
    version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("organization", "source_type", "source_header", "version")]
        ordering = ["source_type", "source_header"]
