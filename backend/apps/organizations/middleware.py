class ActiveOrganizationMiddleware:
    """Attach active organization to request for tenant scoping."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.organization = None
        if request.user.is_authenticated and request.user.active_organization_id:
            request.organization = request.user.active_organization
        return self.get_response(request)
