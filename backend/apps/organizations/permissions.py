from rest_framework.permissions import BasePermission


class HasActiveOrganization(BasePermission):
    message = "Select an active organization before accessing tenant data."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.active_organization_id is not None
        )
