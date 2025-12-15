from django.conf import settings


class ReferralMiddleware:
    """Middleware to handle referral code from URL parameter."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check for referral code in URL parameter
        ref_code = request.GET.get('ref')

        if ref_code:
            # Store in request for later use
            request.referral_code = ref_code.upper()
        else:
            # Check cookie
            request.referral_code = request.COOKIES.get(
                settings.REFERRAL_COOKIE_NAME
            )

        response = self.get_response(request)

        # If referral code was in URL, set it in cookie
        if ref_code and not request.COOKIES.get(settings.REFERRAL_COOKIE_NAME):
            response.set_cookie(
                settings.REFERRAL_COOKIE_NAME,
                ref_code.upper(),
                max_age=settings.REFERRAL_COOKIE_MAX_AGE,
                httponly=True,
                samesite='Lax'
            )

        return response
