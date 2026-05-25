from rest_framework import viewsets

from apps.audits.models import AuditEvent
from apps.audits.serializers import AuditEventSerializer
from apps.organizations.mixins import TenantQuerysetMixin
from apps.organizations.permissions import HasActiveOrganization


class AuditEventViewSet(TenantQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasActiveOrganization]
    serializer_class = AuditEventSerializer

    def get_queryset(self):
        qs = AuditEvent.objects.select_related("actor")
        qs = self.filter_by_tenant(qs)
        params = self.request.query_params
        if params.get("entity_type"):
            qs = qs.filter(entity_type=params["entity_type"])
        if params.get("entity_id"):
            qs = qs.filter(entity_id=params["entity_id"])
        if params.get("batch_id"):
            qs = qs.filter(metadata__batch_id=int(params["batch_id"]))
        return qs
