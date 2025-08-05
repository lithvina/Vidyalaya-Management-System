from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth import logout

class AutoLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            last_activity = request.session.get('last_activity')
            if last_activity:
                elapsed_time = datetime.now() - datetime.strptime(last_activity, "%Y-%m-%d %H:%M:%S")
                if elapsed_time > timedelta(seconds=settings.SESSION_COOKIE_AGE):
                    logout(request)
                    request.session.flush()
            request.session['last_activity'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return self.get_response(request)
