from django.contrib import admin

from .models import ColumnMapping, IngestionBatch


@admin.register(IngestionBatch)
class IngestionBatchAdmin(admin.ModelAdmin):
    list_display = ("file_name", "source_type", "status", "organization", "row_count", "created_at")
    list_filter = ("source_type", "status")


@admin.register(ColumnMapping)
class ColumnMappingAdmin(admin.ModelAdmin):
    list_display = ("organization", "source_type", "source_header", "canonical_field")
