from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from apps.ingestion.models import IngestionBatch
from apps.ingestion.serializers import (
    IngestionBatchCreateSerializer,
    IngestionBatchSerializer,
)
from apps.ingestion.services.pipeline import run_ingestion_pipeline
from apps.organizations.mixins import TenantQuerysetMixin
from apps.organizations.permissions import HasActiveOrganization


class IngestionBatchViewSet(TenantQuerysetMixin, viewsets.ModelViewSet):
    permission_classes = [HasActiveOrganization]
    serializer_class = IngestionBatchSerializer
    parser_classes = [MultiPartParser, FormParser]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        qs = IngestionBatch.objects.select_related("uploaded_by")
        qs = self.filter_by_tenant(qs)
        source = self.request.query_params.get("source_type")
        status_param = self.request.query_params.get("status")
        if source:
            qs = qs.filter(source_type=source)
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def create(self, request, *args, **kwargs):
        serializer = IngestionBatchCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        org = request.user.active_organization
        uploaded_file = serializer.validated_data["file"]
        batch = IngestionBatch.objects.create(
            organization=org,
            source_type=serializer.validated_data["source_type"],
            file_name=uploaded_file.name,
            uploaded_by=request.user,
        )
        content = uploaded_file.read()
        run_ingestion_pipeline(batch, content, request.user)
        batch.refresh_from_db()
        return Response(
            IngestionBatchSerializer(batch).data,
            status=status.HTTP_201_CREATED,
        )
