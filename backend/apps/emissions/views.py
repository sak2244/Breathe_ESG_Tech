from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.emissions.models import NormalizedRecord
from apps.emissions.serializers import (
    ApproveSerializer,
    NormalizedRecordDetailSerializer,
    NormalizedRecordListSerializer,
    RejectSerializer,
)
from apps.organizations.mixins import TenantQuerysetMixin
from apps.organizations.permissions import HasActiveOrganization
from apps.reviews.services import RecordLockedError, approve_record, reject_record


class NormalizedRecordViewSet(TenantQuerysetMixin, viewsets.ReadOnlyModelViewSet):
    permission_classes = [HasActiveOrganization]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return NormalizedRecordDetailSerializer
        return NormalizedRecordListSerializer

    def get_queryset(self):
        qs = NormalizedRecord.objects.select_related("batch", "raw_record").prefetch_related(
            "transformations"
        )
        qs = self.filter_by_tenant(qs)
        params = self.request.query_params
        if params.get("batch_id"):
            qs = qs.filter(batch_id=params["batch_id"])
        if params.get("source_type"):
            qs = qs.filter(source_type=params["source_type"])
        if params.get("validation_state"):
            qs = qs.filter(validation_state=params["validation_state"])
        if params.get("review_status"):
            qs = qs.filter(review_status=params["review_status"])
        if params.get("suspicious") == "true":
            qs = qs.filter(validation_state="suspicious")
        if params.get("pending") == "true":
            qs = qs.filter(review_status="pending_review")
        return qs

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        record = self.get_object()
        serializer = ApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            approve_record(record, request.user, serializer.validated_data.get("notes", ""))
        except RecordLockedError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        record.refresh_from_db()
        return Response(NormalizedRecordDetailSerializer(record).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        record = self.get_object()
        serializer = RejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            reject_record(record, request.user, serializer.validated_data.get("reason", ""))
        except RecordLockedError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        record.refresh_from_db()
        return Response(NormalizedRecordDetailSerializer(record).data)
