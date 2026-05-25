from rest_framework import serializers

from apps.emissions.models import NormalizedRecord, RawRecord, TransformationLog


class RawRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = RawRecord
        fields = ("id", "source_row_index", "payload_json", "checksum", "ingested_at")


class TransformationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransformationLog
        fields = ("id", "rules_applied", "transformed_payload", "transformed_at")


class NormalizedRecordListSerializer(serializers.ModelSerializer):
    batch_file = serializers.CharField(source="batch.file_name", read_only=True)

    class Meta:
        model = NormalizedRecord
        fields = (
            "id",
            "batch_id",
            "batch_file",
            "source_type",
            "scope",
            "category",
            "quantity",
            "unit",
            "activity_date",
            "period_start",
            "period_end",
            "validation_state",
            "review_status",
            "is_locked",
            "facility_code",
            "meter_id",
            "created_at",
        )


class NormalizedRecordDetailSerializer(NormalizedRecordListSerializer):
    raw_record = RawRecordSerializer(read_only=True)
    transformations = TransformationLogSerializer(many=True, read_only=True)
    validation_messages = serializers.JSONField()
    metadata_json = serializers.JSONField()
    lineage = serializers.JSONField()

    class Meta(NormalizedRecordListSerializer.Meta):
        fields = NormalizedRecordListSerializer.Meta.fields + (
            "vendor_code",
            "validation_messages",
            "metadata_json",
            "lineage",
            "approved_at",
            "raw_record",
            "transformations",
        )


class RejectSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class ApproveSerializer(serializers.Serializer):
    notes = serializers.CharField(required=False, allow_blank=True, default="")
