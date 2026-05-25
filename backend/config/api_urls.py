from django.http import JsonResponse
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.audits.views import AuditEventViewSet
from apps.emissions.views import NormalizedRecordViewSet
from apps.ingestion.views import IngestionBatchViewSet
from apps.organizations.views import LoginView, MeView, SetActiveOrgView

router = DefaultRouter()
router.register(r"ingestion/batches", IngestionBatchViewSet, basename="batch")
router.register(r"records", NormalizedRecordViewSet, basename="record")
router.register(r"audit", AuditEventViewSet, basename="audit")

def health(_request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("health/", health),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("me/active-org/", SetActiveOrgView.as_view(), name="active-org"),
    path("", include(router.urls)),
]
