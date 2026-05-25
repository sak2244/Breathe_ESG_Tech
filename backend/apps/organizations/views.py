from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Organization, User
from .serializers import LoginSerializer, SetActiveOrgSerializer, UserSerializer


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        org_id = serializer.validated_data.get("organization_id")
        if org_id:
            user.active_organization_id = org_id
            user.save(update_fields=["active_organization_id"])
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            }
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class SetActiveOrgView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SetActiveOrgSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        org_id = serializer.validated_data["organization_id"]
        if not request.user.memberships.filter(organization_id=org_id).exists():
            return Response(
                {"detail": "Not a member of this organization."},
                status=status.HTTP_403_FORBIDDEN,
            )
        request.user.active_organization_id = org_id
        request.user.save(update_fields=["active_organization_id"])
        return Response(UserSerializer(request.user).data)
