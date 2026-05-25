class TenantQuerysetMixin:
    """Filter querysets to the user's active organization."""

    def get_organization(self):
        return self.request.user.active_organization

    def filter_by_tenant(self, queryset):
        org = self.get_organization()
        if org is None:
            return queryset.none()
        return queryset.filter(organization=org)
