from rest_framework import serializers

from apps.ingestion.models import IngestionBatch, SourceType


class IngestionBatchSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = IngestionBatch
        fields = (
            "id",
            "source_type",
            "status",
            "file_name",
            "uploaded_by",
            "uploaded_by_name",
            "row_count",
            "valid_count",
            "warning_count",
            "suspicious_count",
            "failed_count",
            "error_summary",
            "created_at",
            "completed_at",
        )
        read_only_fields = fields

    def get_uploaded_by_name(self, obj):
        return obj.uploaded_by.username if obj.uploaded_by else None


class IngestionBatchCreateSerializer(serializers.Serializer):
    source_type = serializers.ChoiceField(choices=SourceType.choices)
    file = serializers.FileField()
