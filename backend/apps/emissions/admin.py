from django.contrib import admin

from .models import NormalizedRecord, RawRecord, TransformationLog


@admin.register(RawRecord)
class RawRecordAdmin(admin.ModelAdmin):
    list_display = ("batch", "source_row_index", "organization")


@admin.register(NormalizedRecord)
class NormalizedRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "category", "validation_state", "review_status", "is_locked", "organization")
    list_filter = ("validation_state", "review_status", "source_type")


@admin.register(TransformationLog)
class TransformationLogAdmin(admin.ModelAdmin):
    list_display = ("normalized_record", "transformed_at")
