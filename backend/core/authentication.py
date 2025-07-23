from django.conf import settings
from rest_framework.authentication import CSRFCheck
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication


def enforce_csrf(request):
    """Enforce CSRF validation for cookie-based authentication."""
    check = CSRFCheck(request)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise exceptions.PermissionDenied('CSRF Failed: %s' % reason)


class CookieJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication that reads the token from HTTP-Only cookies.
    Falls back to Authorization header for API clients.
    Enforces CSRF for cookie-based authentication on unsafe methods.
    """

    def authenticate(self, request):
        # First try to get token from cookie
        cookie_name = getattr(settings, 'JWT_COOKIE_NAME', 'access_token')
        raw_token = request.COOKIES.get(cookie_name)

        if raw_token is not None:
            # Enforce CSRF for unsafe methods when using cookie auth
            if request.method not in ('GET', 'HEAD', 'OPTIONS', 'TRACE'):
                enforce_csrf(request)

            validated_token = self.get_validated_token(raw_token)
            return self.get_user(validated_token), validated_token

        # Fall back to header-based authentication for API clients
        return super().authenticate(request)
