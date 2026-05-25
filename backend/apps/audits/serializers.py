from rest_framework import serializers

from apps.audits.models import AuditEvent


class AuditEventSerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = AuditEvent
        fields = (
            "id",
            "action",
            "entity_type",
            "entity_id",
            "actor",
            "actor_name",
            "before_json",
            "after_json",
            "metadata",
            "created_at",
        )

    def get_actor_name(self, obj):
        return obj.actor.username if obj.actor else "system"
