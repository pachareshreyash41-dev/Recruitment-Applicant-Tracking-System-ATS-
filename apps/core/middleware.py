"""Project middleware. Registered in config/settings/base.py MIDDLEWARE."""

from django.utils.cache import add_never_cache_headers


class NoCacheForAuthenticatedMiddleware:
    """Tell browsers not to store pages shown to a logged-in user.

    Candidate pages hold personal data. Without this, pressing Back after
    logging out can show a cached page on a shared computer. Responses that
    already set Cache-Control (the Django admin, views using @never_cache or
    @cache_control) are left as they are. Keep it after
    AuthenticationMiddleware in MIDDLEWARE.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, "user", None)
        if (
            user is not None
            and user.is_authenticated
            and "Cache-Control" not in response.headers
        ):
            add_never_cache_headers(response)
        return response