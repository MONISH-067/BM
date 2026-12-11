import secrets
from datetime import timedelta
from smtplib import SMTPException

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.stages import LoginStage, LoginStageController
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.mfa.totp.internal.auth import generate_totp_secret, hotp_value, format_hotp_value, yield_hotp_counters_from_time
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from cryptography.fernet import Fernet
from base64 import urlsafe_b64encode
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.crypto import salted_hmac, constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from Database.models import Challenge, Member

WINDOW = timedelta(minutes=10)
COOLDOWN = timedelta(seconds=60)
LOCK = timedelta(minutes=15)


class GoogleAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        email = next((a.email.lower() for a in sociallogin.email_addresses if a.verified and a.primary), None)
        if not email or sociallogin.state.get("process") == "connect":
            raise ImmediateHttpResponse(HttpResponseForbidden("Sign in with a verified Google email."))
        request.session["google_identity"] = email


class AccountAdapter(DefaultAccountAdapter):
    def get_login_stages(self):
        return ["Security.auth.EmailStage", "Security.auth.StaffStage"]

    def post_login(self, request, user, **kwargs):
        member = user.member
        request.session["version"] = member.session_version
        request.session["started"] = timezone.now().timestamp()
        response = super().post_login(request, user, **kwargs)
        if request.session.pop("remember_device", False):
            response.set_signed_cookie("bm_device", f"{user.pk}.{member.session_version}", salt="bm-device",
                                       max_age=settings.SESSION_COOKIE_AGE, httponly=True, samesite="Lax",
                                       secure=settings.SESSION_COOKIE_SECURE)
        return response


class EmailStage(LoginStage):
    key = "bm_email"

    def handle(self):
        user = self.login.user
        member, _ = Member.objects.get_or_create(user=user)
        google_email = self.request.session.pop("google_identity", "")
        preview_identity = settings.LOCAL_PREVIEW and user.username == "local-preview" and user.email == "preview@example.invalid"
        if not google_email and not preview_identity:
            return HttpResponseForbidden("Restart sign-in with Google."), False
        if google_email and google_email != user.email.lower():
            return HttpResponseForbidden("Google account email changed. Contact support."), False
        admin_allowed = google_email in settings.ADMIN_EMAILS
        if google_email and (user.is_superuser != admin_allowed or user.is_staff != admin_allowed):
            user.is_superuser = user.is_staff = admin_allowed
            user.save(update_fields=["is_superuser", "is_staff"])
        trusted = self.request.get_signed_cookie("bm_device", default="", salt="bm-device", max_age=settings.SESSION_COOKIE_AGE)
        if google_email and trusted == f"{user.pk}.{member.session_version}":
            return None, True
        self.state["nonce"] = secrets.token_urlsafe(24)
        self.state["message"] = issue_code(member, self.state["nonce"])
        return redirect("verify"), True


class StaffStage(LoginStage):
    key = "bm_staff"

    def handle(self):
        user = self.login.user
        if user.is_staff or user.member.worker:
            self.state["expires"] = (timezone.now() + WINDOW).timestamp()
            self.state["enrollment"] = generate_totp_secret()
            return redirect("staff_verify"), True
        return None, True


def digest(nonce, code):
    return salted_hmac("bm-email-code", nonce + code, algorithm="sha256").hexdigest()


def locked(row, now):
    if row.locked_until and row.locked_until <= now:
        row.locked_until = None
        row.failures = 0
        row.save(update_fields=["locked_until", "failures"])
    return bool(row.locked_until)


def failed(row, now):
    row.failures += 1
    if row.failures >= 5:
        row.locked_until = now + LOCK
    row.save(update_fields=["failures", "locked_until"])
    if row.locked_until:
        return "Too many incorrect codes. Try again in 15 minutes."
    return f"Incorrect code. {5 - row.failures} attempts left."


def issue_code(member, nonce):
    now = timezone.now()
    code = f"{secrets.randbelow(1000000):06d}"
    with transaction.atomic():
        row, _ = Challenge.objects.select_for_update().get_or_create(member=member)
        if locked(row, now):
            return "Too many incorrect codes. Try again in 15 minutes."
        if row.sent_at and row.sent_at + COOLDOWN > now:
            return "A code was requested recently. Wait one minute before requesting another."
        row.nonce, row.digest, row.sent_at = nonce, digest(nonce, code), now
        row.save()
    try:
        send_mail("Your Black Market sign-in code", f"Your verification code is {code}. It expires in 10 minutes.\n\nB M S",
                  settings.DEFAULT_FROM_EMAIL, [member.user.email])
    except (OSError, SMTPException):
        Challenge.objects.filter(pk=row.pk, digest=row.digest).update(digest="", sent_at=None)
        return "The code could not be delivered. Check your email settings and try again."
    return ""


@transaction.atomic
def check_email_code(member, nonce, code):
    row = Challenge.objects.select_for_update().get(member=member)
    now = timezone.now()
    if locked(row, now):
        return "Too many incorrect codes. Try again in 15 minutes."
    if not row.digest or row.nonce != nonce or row.sent_at + WINDOW <= now:
        return "This code is no longer valid. Request a new code."
    if not constant_time_compare(row.digest, digest(nonce, code)):
        return failed(row, now)
    row.digest = ""
    row.failures = 0
    row.save(update_fields=["digest", "failures"])
    return ""


@never_cache
@require_http_methods(["GET", "POST"])
def verify(request):
    stage = LoginStageController.enter(request, EmailStage.key)
    if not stage:
        return redirect("account_login")
    member = stage.login.user.member
    msg = stage.state.get("message", "")
    if request.method == "POST":
        if request.POST.get("action") == "resend":
            msg = issue_code(member, stage.state["nonce"]) or "A fresh code is ready. Use the latest message."
        else:
            msg = check_email_code(member, stage.state["nonce"], request.POST.get("code", "")[:32])
            if not msg:
                request.session["remember_device"] = request.POST.get("remember") == "on"
                return stage.exit()
    return render(request, "verify.html", {"email": member.user.email, "notice": msg, "file_delivery": not settings.EMAIL_HOST})


def cipher():
    key = salted_hmac("bm-authenticator-encryption", "v1", algorithm="sha256").digest()
    return Fernet(urlsafe_b64encode(key))


@never_cache
@require_http_methods(["GET", "POST"])
def staff_verify(request):
    stage = LoginStageController.enter(request, StaffStage.key)
    if not stage or timezone.now().timestamp() >= stage.state["expires"]:
        return redirect("account_login")
    from allauth.mfa.models import Authenticator
    user = stage.login.user
    with transaction.atomic():
        row, _ = Challenge.objects.select_for_update().get_or_create(member=user.member)
        factor = Authenticator.objects.filter(user=user, type="totp").first()
        secret = cipher().decrypt(factor.data["sealed"].encode()).decode() if factor else stage.state["enrollment"]
        msg = ""
        if request.method == "POST":
            now = timezone.now()
            if locked(row, now):
                msg = "Too many incorrect codes. Try again in 15 minutes."
            else:
                code = request.POST.get("code", "")[:16]
                counter = next((n for n in yield_hotp_counters_from_time() if n > row.totp_counter and
                                constant_time_compare(format_hotp_value(hotp_value(secret, n)), code)), None)
                if counter is None:
                    msg = failed(row, now)
                else:
                    if not factor:
                        Authenticator.objects.create(user=user, type="totp", data={"sealed": cipher().encrypt(secret.encode()).decode()})
                    row.totp_counter, row.failures = counter, 0
                    row.save()
                    request.session["staff_factor"] = user.pk
                    return stage.exit()
    return render(request, "verify.html", {"staff": True, "setup_key": secret if not factor else "", "notice": msg})
