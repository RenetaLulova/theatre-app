from django.contrib.auth import logout

class ForceLogoutOnBrowserCloseMiddleware:
    """
    Middleware, който при всяка нова сесия (нов браузър/прозорец) нулира session_key
    и така потребителят винаги започва като logout.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # ако сесията е нова и има потребител логнат → logout
        if not request.session.session_key and request.user.is_authenticated:
            logout(request)

        response = self.get_response(request)
        return response

# core/middleware.py
from django.utils import translation
class ForceBGLanguageMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        translation.activate('bg')
        response = self.get_response(request)
        translation.deactivate()
        return response

