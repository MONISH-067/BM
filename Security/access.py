import time
from django.conf import settings
from django.contrib.auth import logout
from django.http import HttpResponseNotFound
from django.shortcuts import redirect
from Database.models import Member


class SessionPolicy:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in {"/accounts/3rdparty/login/cancelled/", "/accounts/3rdparty/login/error/"}:
            return redirect("account_login")
        if request.path.startswith("/accounts/"):
            allowed = {"/accounts/google/login/", "/accounts/google/login/callback/"}
            if request.path not in allowed or not settings.GOOGLE_ENABLED:
                return HttpResponseNotFound()
        if request.user.is_authenticated:
            member = Member.objects.filter(user=request.user).first()
            now = time.time()
            expired = now - request.session.get("started", 0) >= settings.SESSION_COOKIE_AGE
            if request.user.is_staff:
                expired |= request.user.email.lower() not in settings.ADMIN_EMAILS
                expired |= now - request.session.get("active", request.session.get("started", 0)) >= 7200
                request.session["active"] = now
            if (not member or expired or request.session.get("version") != member.session_version or
                ((request.user.is_staff or member.worker) and request.session.get("staff_factor") != request.user.pk)):
                logout(request)
                return redirect("account_login")
        response = self.get_response(request)
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if not request.path.startswith("/admin/"):
            response["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self' https://accounts.google.com"
        return response
