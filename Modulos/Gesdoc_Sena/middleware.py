import time
from django.conf import settings
from django.contrib.auth import logout
from django.shortcuts import redirect

class AutoLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            return self.get_response(request)

        current_time = time.time()
        last_activity = request.session.get('last_activity', current_time)

        if current_time - last_activity > settings.SESSION_COOKIE_AGE:
            logout(request)
            return redirect('login')  # Redirige al usuario a la página de inicio de sesión

        request.session['last_activity'] = current_time
        return self.get_response(request)
