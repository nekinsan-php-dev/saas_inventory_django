from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.urls import resolve

class TenantPlanMiddleware(MiddlewareMixin):
    """
    Middleware to restrict API access if the user's tenant does not have an active plan.
    """

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Allow unauthenticated routes (e.g., login, registration)
        public_paths = [
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/auth/forgot-password/',
            'api/users'
        ]

        current_path = request.path_info

        # Skip checks for public and admin URLs
        if any(current_path.startswith(path) for path in public_paths):
            return None

        user = getattr(request, "user", None)

        # Skip if user not authenticated
        if not user or not user.is_authenticated:
            return JsonResponse({
                "status": False,
                "message": "Authentication required."
            }, status=401)

        # Skip for superuser/staff users
        if user.is_superuser or user.is_staff:
            return None

        tenant = getattr(user, "tenant", None)

        # Ensure tenant exists
        if not tenant:
            return JsonResponse({
                "status": False,
                "message": "User is not associated with any tenant."
            }, status=403)

        # Check tenant plan
        if not tenant.has_active_plan():  # We'll define this method in Tenant model
            return JsonResponse({
                "status": False,
                "message": "Your tenant does not have an active plan. Please activate a plan to continue."
            }, status=403)

        # Allow request to continue
        return None
