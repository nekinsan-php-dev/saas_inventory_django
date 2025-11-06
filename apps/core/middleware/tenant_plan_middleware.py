from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

class TenantPlanMiddleware(MiddlewareMixin):
    """
    Middleware to restrict API access if the user's tenant does not have an active plan.
    """

    def process_view(self, request, view_func, view_args, view_kwargs):
        public_paths = [
            '/api/v1/auth/login/',
            '/api/v1/auth/register/',
            '/api/auth/forgot-password/',
            '/api/users',
            '/media/',  # ✅ add this line
        ]

        current_path = request.path_info

        # Allow unauthenticated routes
        if any(current_path.startswith(path) for path in public_paths):
            return None

        # Try authenticating JWT manually
        jwt_auth = JWTAuthentication()
        try:
            user_auth_tuple = jwt_auth.authenticate(request)
        except AuthenticationFailed:
            return JsonResponse({
                "status": False,
                "message": "Invalid or expired token."
            }, status=401)

        if not user_auth_tuple:
            return JsonResponse({
                "status": False,
                "message": "Authentication required."
            }, status=401)

        # Assign the authenticated user
        user, token = user_auth_tuple
        request.user = user

        # Allow admin users
        if user.is_superuser or user.is_staff:
            return None

        tenant = getattr(user, "tenant", None)

        if not tenant:
            return JsonResponse({
                "status": False,
                "message": "User is not associated with any tenant."
            }, status=403)

        if not tenant.has_active_plan():  # assumes method exists on Tenant model
            return JsonResponse({
                "status": False,
                "message": "Your tenant does not have an active plan. Please activate a plan to continue."
            }, status=403)

        return None
